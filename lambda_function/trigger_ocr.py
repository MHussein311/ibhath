import os
import json
import urllib.parse
import boto3
import logging

# Configure logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Get the SQS queue URL from the environment variables set by Terraform
SQS_QUEUE_URL = os.environ.get('SQS_QUEUE_URL')

# Initialize the SQS client
sqs_client = boto3.client('sqs')

def lambda_handler(event, context):
    """
    This function is triggered by an S3 event. It extracts the S3 object
    details and sends them as a message to an SQS queue.
    """
    if not SQS_QUEUE_URL:
        logger.error("FATAL: SQS_QUEUE_URL environment variable is not set.")
        return {'statusCode': 500, 'body': 'SQS_QUEUE_URL not configured.'}

    logger.info(f"Received event: {json.dumps(event)}")

    try:
        # Extract bucket name and object key from the S3 event record
        s3_record = event['Records'][0]['s3']
        bucket_name = s3_record['bucket']['name']
        object_key = urllib.parse.unquote_plus(s3_record['object']['key'], encoding='utf-8')

        logger.info(f"Processing s3://{bucket_name}/{object_key}")

        # Construct the message to be sent to the OCR processor
        message_body = {
            's3': {
                'bucket': {'name': bucket_name},
                'object': {'key': object_key}
            }
        }

        # Send the message to the SQS queue
        response = sqs_client.send_message(
            QueueUrl=SQS_QUEUE_URL,
            MessageBody=json.dumps(message_body)
        )

        logger.info(f"Message sent to SQS. MessageId: {response['MessageId']}")
        return {'statusCode': 200, 'body': 'Message sent to SQS successfully.'}

    except KeyError as e:
        logger.error(f"Error parsing S3 event: Missing key {e}")
        return {'statusCode': 400, 'body': 'Malformed S3 event.'}
    except Exception as e:
        logger.error(f"An unexpected error occurred: {e}")
        return {'statusCode': 500, 'body': 'Internal server error.'}