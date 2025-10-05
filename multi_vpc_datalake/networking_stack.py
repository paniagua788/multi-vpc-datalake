from aws_cdk import (
    Stack,
    aws_ec2 as ec2,
    CfnOutput,
    Tags
)
from constructs import Construct

class NetworkingStack(Stack):
    """
    Stack que crea una arquitectura multi-VPC con Transit Gateway.
    Incluye 3 VPCs (Dev, Staging, Prod) interconectadas.
    """

    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # VPC de Desarrollo
        self.dev_vpc = ec2.Vpc(
            self, "DevVPC",
            vpc_name="dev-vpc",
            ip_addresses=ec2.IpAddresses.cidr("10.0.0.0/16"),
            max_azs=2,
            nat_gateways=1,  # Para ahorrar costos, solo 1 NAT Gateway
            subnet_configuration=[
                ec2.SubnetConfiguration(
                    name="Public",
                    subnet_type=ec2.SubnetType.PUBLIC,
                    cidr_mask=24
                ),
                ec2.SubnetConfiguration(
                    name="Private",
                    subnet_type=ec2.SubnetType.PRIVATE_WITH_EGRESS,
                    cidr_mask=24
                )
            ]
        )
        Tags.of(self.dev_vpc).add("Environment", "Development")

        # VPC de Staging
        self.staging_vpc = ec2.Vpc(
            self, "StagingVPC",
            vpc_name="staging-vpc",
            ip_addresses=ec2.IpAddresses.cidr("10.1.0.0/16"),
            max_azs=2,
            nat_gateways=1,
            subnet_configuration=[
                ec2.SubnetConfiguration(
                    name="Public",
                    subnet_type=ec2.SubnetType.PUBLIC,
                    cidr_mask=24
                ),
                ec2.SubnetConfiguration(
                    name="Private",
                    subnet_type=ec2.SubnetType.PRIVATE_WITH_EGRESS,
                    cidr_mask=24
                )
            ]
        )
        Tags.of(self.staging_vpc).add("Environment", "Staging")

        # VPC de Producción
        self.prod_vpc = ec2.Vpc(
            self, "ProdVPC",
            vpc_name="prod-vpc",
            ip_addresses=ec2.IpAddresses.cidr("10.2.0.0/16"),
            max_azs=2,
            nat_gateways=1,
            subnet_configuration=[
                ec2.SubnetConfiguration(
                    name="Public",
                    subnet_type=ec2.SubnetType.PUBLIC,
                    cidr_mask=24
                ),
                ec2.SubnetConfiguration(
                    name="Private",
                    subnet_type=ec2.SubnetType.PRIVATE_WITH_EGRESS,
                    cidr_mask=24
                )
            ]
        )
        Tags.of(self.prod_vpc).add("Environment", "Production")

        # Transit Gateway - Hub central para conectar las VPCs
        self.transit_gateway = ec2.CfnTransitGateway(
            self, "TransitGateway",
            description="Transit Gateway for multi-VPC connectivity",
            default_route_table_association="enable",
            default_route_table_propagation="enable",
            dns_support="enable",
            vpn_ecmp_support="enable",
            tags=[{"key": "Name", "value": "main-tgw"}]
        )

        # Attachments: Conectar cada VPC al Transit Gateway
        dev_attachment = ec2.CfnTransitGatewayAttachment(
            self, "DevTGWAttachment",
            transit_gateway_id=self.transit_gateway.ref,
            vpc_id=self.dev_vpc.vpc_id,
            subnet_ids=[subnet.subnet_id for subnet in self.dev_vpc.private_subnets],
            tags=[{"key": "Name", "value": "dev-tgw-attachment"}]
        )

        staging_attachment = ec2.CfnTransitGatewayAttachment(
            self, "StagingTGWAttachment",
            transit_gateway_id=self.transit_gateway.ref,
            vpc_id=self.staging_vpc.vpc_id,
            subnet_ids=[subnet.subnet_id for subnet in self.staging_vpc.private_subnets],
            tags=[{"key": "Name", "value": "staging-tgw-attachment"}]
        )

        prod_attachment = ec2.CfnTransitGatewayAttachment(
            self, "ProdTGWAttachment",
            transit_gateway_id=self.transit_gateway.ref,
            vpc_id=self.prod_vpc.vpc_id,
            subnet_ids=[subnet.subnet_id for subnet in self.prod_vpc.private_subnets],
            tags=[{"key": "Name", "value": "prod-tgw-attachment"}]
        )

        # Agregar rutas en cada VPC para comunicarse a través del TGW
        # Dev VPC routes
        for subnet in self.dev_vpc.private_subnets:
            ec2.CfnRoute(
                self, f"DevToTGW-{subnet.node.addr}",
                route_table_id=subnet.route_table.route_table_id,
                destination_cidr_block="10.0.0.0/8",  # Ruta a todas las VPCs 10.x
                transit_gateway_id=self.transit_gateway.ref
            ).add_dependency(dev_attachment)

        # Staging VPC routes
        for subnet in self.staging_vpc.private_subnets:
            ec2.CfnRoute(
                self, f"StagingToTGW-{subnet.node.addr}",
                route_table_id=subnet.route_table.route_table_id,
                destination_cidr_block="10.0.0.0/8",
                transit_gateway_id=self.transit_gateway.ref
            ).add_dependency(staging_attachment)

        # Prod VPC routes
        for subnet in self.prod_vpc.private_subnets:
            ec2.CfnRoute(
                self, f"ProdToTGW-{subnet.node.addr}",
                route_table_id=subnet.route_table.route_table_id,
                destination_cidr_block="10.0.0.0/8",
                transit_gateway_id=self.transit_gateway.ref
            ).add_dependency(prod_attachment)

        # Outputs para referencia
        CfnOutput(self, "DevVpcId", value=self.dev_vpc.vpc_id, 
                  description="Dev VPC ID")
        CfnOutput(self, "StagingVpcId", value=self.staging_vpc.vpc_id,
                  description="Staging VPC ID")
        CfnOutput(self, "ProdVpcId", value=self.prod_vpc.vpc_id,
                  description="Production VPC ID")
        CfnOutput(self, "TransitGatewayId", value=self.transit_gateway.ref,
                  description="Transit Gateway ID")