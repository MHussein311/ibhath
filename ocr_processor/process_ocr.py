import os
import re
import boto3
import pytesseract
import tempfile
import logging
from pdf2image import convert_from_path
from elasticsearch_dsl import connections, Document, Text, Keyword
from elasticsearch.helpers import bulk


logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

SQS_QUEUE_URL = os.environ.get("SQS_QUEUE_URL")
S3_BUCKET_NAME = os.environ.get("S3_BUCKET")
ES_HOST = os.environ.get("ELASTICSEARCH_HOST", "localhost")
ES_PORT = int(os.environ.get("ELASTICSEARCH_PORT", 9200))


def strip_diacritics(text: str) -> str:
    arabic_diacritics = re.compile("""
                                 ّ    | # Shadda
                                 َ    | # Fatha
                                 ً    | # Tanwin Fath
                                 ُ    | # Damma
                                 ٌ    | # Tanwin Damm
                                 ِ    | # Kasra
                                 ٍ    | # Tanwin Kasr
                                 ْ    | # Sukun
                                 ـ     # Tatweel/Kashida
                             """, re.VERBOSE)
    return re.sub(arabic_diacritics, '', text)

# --- Elasticsearch Document Mapping ---
# Defines the structure of our search index
class PDFDocument(Document):
    file_name = Keyword()
    content_raw = Text()
    content_normalized = Text(analyzer='standard') # For diacritics-agnostic search

    class Index:
        name = 'ibhath_documents'
        settings = {
          "number_of_shards": 1,
          "number_of_replicas": 0
        }

def setup_elasticsearch():
    """Connects to Elasticsearch and creates the index if it doesn't exist."""
    logging.info(f"Connecting to Elasticsearch at {ES_HOST}:{ES_PORT}")
    connections.create_connection(hosts=[{'host': ES_HOST, 'port': ES_PORT}])
    if not PDFDocument._index.exists():
        logging.info(f"Creating Elasticsearch index: {PDFDocument._index._name}")
        PDFDocument.init()
    else:
        logging.info("Elasticsearch index already exists.")

def process_message(message):
    """Processes a single message from the SQS queue."""
    receipt_handle = message['ReceiptHandle']
    try:
        s3_info = message['Body']
        s3_bucket = s3_info['s3']['bucket']['name']
        s3_key = s3_info['s3']['object']['key']

        logging.info(f"Processing file: s3://{s3_bucket}/{s3_key}")

        with tempfile.TemporaryDirectory() as tempdir:
            pdf_path = os.path.join(tempdir, os.path.basename(s3_key))
       
            s3_client = boto3.client('s3')
            s3_client.download_file(s3_bucket, s3_key, pdf_path)
            logging.info(f"Successfully downloaded {os.path.basename(s3_key)}.")
            
            images = convert_from_path(pdf_path)
            full_text_raw = ""
            for i, image in enumerate(images):
                text = pytesseract.image_to_string(image, lang='ara')
                full_text_raw += text + "\n"
                logging.info(f"Processed page {i+1}/{len(images)}")

            full_text_normalized = strip_diacritics(full_text_raw)


            doc = PDFDocument(
                meta={'id': s3_key}, 
                file_name=os.path.basename(s3_key),
                content_raw=full_text_raw,
                content_normalized=full_text_normalized
            )
            doc.save()
            logging.info(f"Successfully indexed document: {s3_key}")

        sqs_client = boto3.client('sqs')
        sqs_client.delete_message(QueueUrl=SQS_QUEUE_URL, ReceiptHandle=receipt_handle)
        logging.info(f"Deleted message from queue for {s3_key}")

    except Exception as e:
        logging.error(f"Failed to process message. Error: {e}")


def main():
    """Main loop to poll the SQS queue for messages."""
    if not all([SQS_QUEUE_URL, S3_BUCKET_NAME]):
        logging.error("Missing critical environment variables: SQS_QUEUE_URL and S3_BUCKET.")
        return

    setup_elasticsearch()
    sqs_client = boto3.client('sqs')
    logging.info(f"Worker started. Polling SQS queue: {SQS_QUEUE_URL}")

    while True:
        response = sqs_client.receive_message(
            QueueUrl=SQS_QUEUE_URL,
            MaxNumberOfMessages=1,
            WaitTimeSeconds=20 
        )

        if "Messages" in response:
            for message in response["Messages"]:
                process_message(message)
        else:
            logging.info("Queue is empty. Waiting for new messages...")

if __name__ == "__main__":
    main()