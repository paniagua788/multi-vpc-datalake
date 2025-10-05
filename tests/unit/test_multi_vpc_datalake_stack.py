import aws_cdk as core
import aws_cdk.assertions as assertions

from multi_vpc_datalake.multi_vpc_datalake_stack import MultiVpcDatalakeStack

# example tests. To run these tests, uncomment this file along with the example
# resource in multi_vpc_datalake/multi_vpc_datalake_stack.py
def test_sqs_queue_created():
    app = core.App()
    stack = MultiVpcDatalakeStack(app, "multi-vpc-datalake")
    template = assertions.Template.from_stack(stack)

#     template.has_resource_properties("AWS::SQS::Queue", {
#         "VisibilityTimeout": 300
#     })
