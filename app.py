#!/usr/bin/env python3
import os
import aws_cdk as cdk
from multi_vpc_datalake.networking_stack import NetworkingStack
from multi_vpc_datalake.datalake_stack import DataLakeStack

app = cdk.App()

# Obtener información de la cuenta y región
env = cdk.Environment(
    account=os.environ.get("CDK_DEFAULT_ACCOUNT"),
    region=os.environ.get("CDK_DEFAULT_REGION", "us-east-1")
)

# Stack 1: Infraestructura de red (VPCs + Transit Gateway)
networking_stack = NetworkingStack(
    app, 
    "NetworkingStack",
    env=env,
    description="Multi-VPC architecture with Transit Gateway"
)

# Stack 2: Data Lake (S3 + Glue)
datalake_stack = DataLakeStack(
    app, 
    "DataLakeStack",
    env=env,
    description="S3-based Data Lake with Glue catalog"
)

# Tags globales para todos los recursos
cdk.Tags.of(app).add("Project", "MultiVpcDataLake")
cdk.Tags.of(app).add("ManagedBy", "CDK")
cdk.Tags.of(app).add("Environment", "Learning")

app.synth()