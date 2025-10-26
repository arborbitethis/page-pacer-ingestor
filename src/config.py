"""Configuration management for the ingestion tool."""

import os
from dataclasses import dataclass
from dotenv import load_dotenv


@dataclass
class R2Config:
    """Cloudflare R2 configuration."""

    account_id: str
    access_key_id: str
    secret_access_key: str
    bucket_name: str
    endpoint_url: str


def load_config() -> R2Config:
    """Load configuration from environment variables.

    Returns:
        R2Config: Configuration object with R2 credentials.

    Raises:
        ValueError: If required environment variables are missing.
    """
    load_dotenv()

    required_vars = [
        'R2_ACCOUNT_ID',
        'R2_ACCESS_KEY_ID',
        'R2_SECRET_ACCESS_KEY',
        'R2_BUCKET_NAME',
        'R2_ENDPOINT_URL'
    ]

    missing_vars = [var for var in required_vars if not os.getenv(var)]
    if missing_vars:
        raise ValueError(
            f"Missing required environment variables: {', '.join(missing_vars)}\n"
            "Please set them in your .env file or environment."
        )

    return R2Config(
        account_id=os.getenv('R2_ACCOUNT_ID'),
        access_key_id=os.getenv('R2_ACCESS_KEY_ID'),
        secret_access_key=os.getenv('R2_SECRET_ACCESS_KEY'),
        bucket_name=os.getenv('R2_BUCKET_NAME'),
        endpoint_url=os.getenv('R2_ENDPOINT_URL')
    )
