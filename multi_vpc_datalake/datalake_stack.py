from aws_cdk import (
    Stack,
    aws_s3 as s3,
    aws_glue as glue,
    aws_iam as iam,
    RemovalPolicy,
    CfnOutput,
    Duration
)
from constructs import Construct

class DataLakeStack(Stack):
    """
    Stack que implementa un Data Lake con arquitectura de capas:
    - Raw: Datos crudos
    - Processed: Datos transformados
    - Curated: Datos listos para análisis
    Incluye Glue Data Catalog para metadata.
    """

    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # Bucket principal del Data Lake con estructura de carpetas
        self.datalake_bucket = s3.Bucket(
            self, "DataLakeBucket",
            bucket_name=f"datalake-{self.account}-{self.region}",
            versioned=True,  # Versionamiento para protección de datos
            encryption=s3.BucketEncryption.S3_MANAGED,  # Cifrado en reposo
            block_public_access=s3.BlockPublicAccess.BLOCK_ALL,  # Seguridad
            removal_policy=RemovalPolicy.DESTROY,  # Para desarrollo/pruebas
            auto_delete_objects=True,  # Limpieza automática al destruir
            lifecycle_rules=[
                # Mover datos antiguos de raw a clases más baratas
                s3.LifecycleRule(
                    id="ArchiveRawData",
                    prefix="raw/",
                    transitions=[
                        s3.Transition(
                            storage_class=s3.StorageClass.INTELLIGENT_TIERING,
                            transition_after=Duration.days(30)
                        ),
                        s3.Transition(
                            storage_class=s3.StorageClass.GLACIER,
                            transition_after=Duration.days(90)
                        )
                    ]
                ),
                # Expirar datos temporales
                s3.LifecycleRule(
                    id="DeleteTempData",
                    prefix="temp/",
                    expiration=Duration.days(7)
                )
            ]
        )

        # Glue Database - Catálogo de metadata
        self.glue_database = glue.CfnDatabase(
            self, "DataLakeDatabase",
            catalog_id=self.account,
            database_input=glue.CfnDatabase.DatabaseInputProperty(
                name="datalake_db",
                description="Data Lake metadata catalog",
                location_uri=f"s3://{self.datalake_bucket.bucket_name}/"
            )
        )

        # IAM Role para Glue Crawler
        self.glue_role = iam.Role(
            self, "GlueServiceRole",
            assumed_by=iam.ServicePrincipal("glue.amazonaws.com"),
            managed_policies=[
                iam.ManagedPolicy.from_aws_managed_policy_name(
                    "service-role/AWSGlueServiceRole"
                )
            ]
        )

        # Permisos para que Glue acceda al bucket
        self.datalake_bucket.grant_read_write(self.glue_role)

        # Glue Crawler para capa RAW
        self.raw_crawler = glue.CfnCrawler(
            self, "RawDataCrawler",
            name="raw-data-crawler",
            role=self.glue_role.role_arn,
            database_name=self.glue_database.ref,
            targets=glue.CfnCrawler.TargetsProperty(
                s3_targets=[
                    glue.CfnCrawler.S3TargetProperty(
                        path=f"s3://{self.datalake_bucket.bucket_name}/raw/"
                    )
                ]
            ),
            schema_change_policy=glue.CfnCrawler.SchemaChangePolicyProperty(
                update_behavior="UPDATE_IN_DATABASE",
                delete_behavior="LOG"
            ),
            description="Crawls raw data layer"
        )

        # Glue Crawler para capa PROCESSED
        self.processed_crawler = glue.CfnCrawler(
            self, "ProcessedDataCrawler",
            name="processed-data-crawler",
            role=self.glue_role.role_arn,
            database_name=self.glue_database.ref,
            targets=glue.CfnCrawler.TargetsProperty(
                s3_targets=[
                    glue.CfnCrawler.S3TargetProperty(
                        path=f"s3://{self.datalake_bucket.bucket_name}/processed/"
                    )
                ]
            ),
            schema_change_policy=glue.CfnCrawler.SchemaChangePolicyProperty(
                update_behavior="UPDATE_IN_DATABASE",
                delete_behavior="LOG"
            ),
            description="Crawls processed data layer"
        )

        # Glue Crawler para capa CURATED
        self.curated_crawler = glue.CfnCrawler(
            self, "CuratedDataCrawler",
            name="curated-data-crawler",
            role=self.glue_role.role_arn,
            database_name=self.glue_database.ref,
            targets=glue.CfnCrawler.TargetsProperty(
                s3_targets=[
                    glue.CfnCrawler.S3TargetProperty(
                        path=f"s3://{self.datalake_bucket.bucket_name}/curated/"
                    )
                ]
            ),
            schema_change_policy=glue.CfnCrawler.SchemaChangePolicyProperty(
                update_behavior="UPDATE_IN_DATABASE",
                delete_behavior="LOG"
            ),
            description="Crawls curated data layer"
        )

        # Outputs útiles
        CfnOutput(
            self, "DataLakeBucketName",
            value=self.datalake_bucket.bucket_name,
            description="Name of the Data Lake S3 bucket"
        )
        
        CfnOutput(
            self, "DataLakeBucketArn",
            value=self.datalake_bucket.bucket_arn,
            description="ARN of the Data Lake S3 bucket"
        )
        
        CfnOutput(
            self, "GlueDatabaseName",
            value=self.glue_database.ref,
            description="Name of the Glue database"
        )
        
        CfnOutput(
            self, "GlueRoleArn",
            value=self.glue_role.role_arn,
            description="ARN of the Glue service role"
        )
        
        CfnOutput(
            self, "DataLakeConsoleUrl",
            value=f"https://s3.console.aws.amazon.com/s3/buckets/{self.datalake_bucket.bucket_name}",
            description="Console URL for the Data Lake bucket"
        )