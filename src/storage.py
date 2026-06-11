import boto3
import json
import os
import logging
from botocore.client import Config
from botocore.exceptions import ClientError
from pathlib import Path

logger = logging.getLogger(__name__)

BRONZE_BUCKET = "weather-bronze"
SILVER_BUCKET = "weather-silver"


def get_minio_client():
    return boto3.client(
        "s3",
        endpoint_url=os.getenv("MINIO_ENDPOINT", "http://minio:9000"),
        aws_access_key_id=os.getenv("MINIO_ROOT_USER", "minioadmin"),
        aws_secret_access_key=os.getenv("MINIO_ROOT_PASSWORD", "minioadmin"),
        config=Config(signature_version="s3v4"),
        region_name="us-east-1",
    )


def ensure_bucket(client, bucket_name: str):
    try:
        client.head_bucket(Bucket=bucket_name)
    except ClientError:
        client.create_bucket(Bucket=bucket_name)
        logger.info(f"Bucket '{bucket_name}' criado.")


def upload_raw_json(data: dict, city_slug: str, execution_date: str) -> str:
    """Salva JSON bruto no bucket bronze. Retorna a key S3."""
    client = get_minio_client()
    ensure_bucket(client, BRONZE_BUCKET)

    key = f"{city_slug}/{execution_date}/raw.json"
    body = json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")
    client.put_object(Bucket=BRONZE_BUCKET, Key=key, Body=body, ContentType="application/json")

    logger.info(f"[bronze] Salvo: s3://{BRONZE_BUCKET}/{key}")
    return key


def download_raw_json(key: str) -> dict:
    """Lê JSON bruto do bucket bronze."""
    client = get_minio_client()
    response = client.get_object(Bucket=BRONZE_BUCKET, Key=key)
    return json.loads(response["Body"].read().decode("utf-8"))


def upload_parquet(local_path: str, city_slug: str, execution_date: str) -> str:
    """Salva Parquet transformado no bucket silver. Retorna a key S3."""
    client = get_minio_client()
    ensure_bucket(client, SILVER_BUCKET)

    key = f"{city_slug}/{execution_date}/data.parquet"
    with open(local_path, "rb") as f:
        client.put_object(Bucket=SILVER_BUCKET, Key=key, Body=f)

    logger.info(f"[silver] Salvo: s3://{SILVER_BUCKET}/{key}")
    return key


def download_parquet(key: str, local_path: str):
    """Baixa Parquet do bucket silver para path local."""
    client = get_minio_client()
    Path(local_path).parent.mkdir(parents=True, exist_ok=True)
    client.download_file(Bucket=SILVER_BUCKET, Key=key, Filename=local_path)
    logger.info(f"[silver] Baixado: s3://{SILVER_BUCKET}/{key} → {local_path}")
