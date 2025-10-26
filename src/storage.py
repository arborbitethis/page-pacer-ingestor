"""Cloudflare R2 storage integration."""

import json
from datetime import datetime
from typing import Dict, Any
import boto3
from botocore.exceptions import ClientError

from .config import R2Config


class R2Storage:
    """Cloudflare R2 storage client."""

    def __init__(self, config: R2Config):
        """Initialize R2 storage client.

        Args:
            config: R2 configuration object.
        """
        self.config = config
        self.client = boto3.client(
            's3',
            endpoint_url=config.endpoint_url,
            aws_access_key_id=config.access_key_id,
            aws_secret_access_key=config.secret_access_key,
            region_name='auto'  # R2 uses 'auto' for region
        )
        self.bucket_name = config.bucket_name

    def upload_book(self,
                    book_id: int,
                    title: str,
                    author: str,
                    content: str,
                    metadata: Dict[str, Any] = None) -> str:
        """Upload a book to R2 storage.

        Args:
            book_id: The Gutenberg book ID.
            title: The book title.
            author: The book author.
            content: The cleaned book text.
            metadata: Additional metadata to store.

        Returns:
            The key (path) where the book was stored.

        Raises:
            Exception: If upload fails.
        """
        # Create a clean filename from title
        safe_title = self._sanitize_filename(title)
        timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')

        # Object key structure: books/{book_id}/{safe_title}.txt
        key = f"books/{book_id}/{safe_title}.txt"

        # Prepare metadata
        book_metadata = {
            'book-id': str(book_id),
            'title': title,
            'author': author,
            'ingested-at': datetime.utcnow().isoformat(),
            'word-count': str(len(content.split()))
        }

        if metadata:
            book_metadata.update({
                k: str(v) for k, v in metadata.items()
            })

        try:
            # Upload the book text
            self.client.put_object(
                Bucket=self.bucket_name,
                Key=key,
                Body=content.encode('utf-8'),
                ContentType='text/plain; charset=utf-8',
                Metadata=book_metadata
            )

            # Also upload a JSON metadata file
            metadata_key = f"books/{book_id}/metadata.json"
            metadata_content = {
                'book_id': book_id,
                'title': title,
                'author': author,
                'ingested_at': datetime.utcnow().isoformat(),
                'word_count': len(content.split()),
                'character_count': len(content),
                'text_file': key
            }
            if metadata:
                metadata_content.update(metadata)

            self.client.put_object(
                Bucket=self.bucket_name,
                Key=metadata_key,
                Body=json.dumps(metadata_content, indent=2).encode('utf-8'),
                ContentType='application/json'
            )

            return key

        except ClientError as e:
            raise Exception(f"Failed to upload book to R2: {e}")

    def book_exists(self, book_id: int) -> bool:
        """Check if a book already exists in storage.

        Args:
            book_id: The Gutenberg book ID.

        Returns:
            True if the book exists, False otherwise.
        """
        try:
            # Check if metadata file exists
            metadata_key = f"books/{book_id}/metadata.json"
            self.client.head_object(Bucket=self.bucket_name, Key=metadata_key)
            return True
        except ClientError:
            return False

    def get_book_metadata(self, book_id: int) -> Dict[str, Any]:
        """Retrieve book metadata from storage.

        Args:
            book_id: The Gutenberg book ID.

        Returns:
            Dictionary containing book metadata.

        Raises:
            Exception: If metadata cannot be retrieved.
        """
        try:
            metadata_key = f"books/{book_id}/metadata.json"
            response = self.client.get_object(
                Bucket=self.bucket_name,
                Key=metadata_key
            )
            content = response['Body'].read().decode('utf-8')
            return json.loads(content)
        except ClientError as e:
            raise Exception(f"Failed to get book metadata: {e}")

    def list_books(self, prefix: str = "books/") -> list:
        """List all books in storage.

        Args:
            prefix: The prefix to filter by.

        Returns:
            List of book metadata dictionaries.
        """
        books = []
        try:
            paginator = self.client.get_paginator('list_objects_v2')
            pages = paginator.paginate(
                Bucket=self.bucket_name,
                Prefix=prefix
            )

            for page in pages:
                if 'Contents' not in page:
                    continue

                for obj in page['Contents']:
                    if obj['Key'].endswith('metadata.json'):
                        try:
                            metadata = self.get_book_metadata(
                                int(obj['Key'].split('/')[1])
                            )
                            books.append(metadata)
                        except (ValueError, Exception):
                            continue

        except ClientError as e:
            raise Exception(f"Failed to list books: {e}")

        return books

    @staticmethod
    def _sanitize_filename(filename: str) -> str:
        """Sanitize a filename for storage.

        Args:
            filename: The original filename.

        Returns:
            A sanitized filename safe for storage.
        """
        # Remove or replace invalid characters
        safe = filename.lower()
        safe = safe.replace(' ', '_')
        safe = ''.join(c for c in safe if c.isalnum() or c in ('_', '-'))
        # Limit length
        return safe[:100]
