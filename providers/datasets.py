# providers/datasets.py

import os
import boto3
import botocore
import logging
import subprocess

def setup_logger():
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def aws_credentials() -> tuple[str, str, str]:
    """
    Get AWS credentials from environment variables or generate them if not found.
    """
    access_key_id: str= os.getenv("AWS_ACCESS_KEY_ID", "")
    secret_access_key: str = os.getenv("AWS_SECRET_ACCESS_KEY", "")
    session_token: str = os.getenv("AWS_SESSION_TOKEN", "")

    if not access_key_id or not secret_access_key or not session_token:
        logging.info("AWS credentials not found, generating...")

        try:
            subprocess.run(["python", "providers/credentials.py"])
        except subprocess.CalledProcessError as e:
            logging.error(f"Failed to generate AWS credentials: {e}")
            raise

        logging.info("AWS credentials generated")
        access_key_id: str = os.getenv("AWS_ACCESS_KEY_ID", "")
        secret_access_key: str = os.getenv("AWS_SECRET_ACCESS_KEY", "")
        session_token: str = os.getenv("AWS_SESSION_TOKEN", "")

        if not access_key_id or not secret_access_key or not session_token:
            logging.error("AWS credentials not found")
            raise
        
    return access_key_id, secret_access_key, session_token

def handler(event: dict) -> None:
    """
    Download dataset from S3 bucket.
    """
    setup_logger()
    
    creds: tuple = aws_credentials()

    logging.info("Initializing S3 client...")
    s3 = boto3.client("s3",
        aws_access_key_id=creds[0],
        aws_secret_access_key=creds[1],
        aws_session_token=creds[2],
        region_name="us-west-2"
    )
    bucket_prefix: str = event["bucket_prefix"]
    dataset: str = event["dataset"]

    try:
        os.chdir("providers")
        logging.info("Changed working directory to providers")
    except FileNotFoundError:
        pass

    try:
        os.mkdir("data")
        logging.info("Created data directory")
    except FileExistsError:
        pass

    try:
        logging.info(f"Downloading dataset {dataset}...")
        s3.download_file(bucket_prefix, f"{dataset}.nc", f"data/{dataset}.nc")
        logging.info(f"Dataset {dataset} downloaded")
    except botocore.exceptions.ClientError as e:
        if e.response["Error"]["Code"] == "404":
            logging.error(f"(404) Dataset {dataset} not found")
            raise
        else:
            logging.error(f"Failed to download dataset {dataset}: {e}")
            raise
    