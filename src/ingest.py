#!/usr/bin/env python3
"""Main ingestion script for Project Gutenberg books."""

import sys
import click
from typing import Optional

from .config import load_config
from .gutenberg import GutenbergFetcher
from .text_cleaner import TextCleaner
from .storage import R2Storage


@click.group()
def cli():
    """Page Pacer Ingestor - Ingest Project Gutenberg books to Cloudflare R2."""
    pass


@cli.command()
@click.argument('title')
@click.option('--book-id', type=int, help='Specify book ID directly instead of searching')
@click.option('--skip-if-exists', is_flag=True, help='Skip if book already exists in storage')
@click.option('--no-clean', is_flag=True, help='Skip text cleaning (keep headers/footers)')
def ingest(title: str, book_id: Optional[int], skip_if_exists: bool, no_clean: bool):
    """Ingest a book by title or ID.

    TITLE: The book title to search for (or a label if using --book-id)
    """
    try:
        # Load configuration
        click.echo("Loading configuration...")
        config = load_config()

        # Initialize components
        fetcher = GutenbergFetcher()
        cleaner = TextCleaner()
        storage = R2Storage(config)

        # Get book information
        if book_id:
            click.echo(f"Using book ID: {book_id}")
            book = None  # We'll download directly
        else:
            click.echo(f"Searching for: {title}")
            book = fetcher.get_book_by_title(title)

            if not book:
                click.echo(f"❌ No book found matching '{title}'", err=True)
                sys.exit(1)

            book_id = book.book_id
            click.echo(f"Found: {book.title} by {book.author} (ID: {book.book_id})")

        # Check if already exists
        if skip_if_exists and storage.book_exists(book_id):
            click.echo(f"✓ Book {book_id} already exists in storage. Skipping.")
            return

        # Download book
        click.echo("Downloading book...")
        raw_text = fetcher.download_book(book_id)
        click.echo(f"Downloaded {len(raw_text):,} characters")

        # Clean text
        if no_clean:
            click.echo("Skipping text cleaning (--no-clean)")
            cleaned_text = raw_text
        else:
            click.echo("Cleaning text...")
            cleaned_text = cleaner.clean(raw_text)
            word_count = cleaner.get_word_count(cleaned_text)
            click.echo(f"Cleaned text: ~{word_count:,} words")

        # Get book info for metadata
        if not book:
            # If we used book_id directly, try to extract info from text
            book_title = title
            book_author = "Unknown"
        else:
            book_title = book.title
            book_author = book.author

        # Upload to R2
        click.echo("Uploading to Cloudflare R2...")
        key = storage.upload_book(
            book_id=book_id,
            title=book_title,
            author=book_author,
            content=cleaned_text
        )

        click.echo(f"✓ Successfully ingested book to: {key}")

    except ValueError as e:
        click.echo(f"❌ Configuration error: {e}", err=True)
        sys.exit(1)
    except Exception as e:
        click.echo(f"❌ Error: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.argument('query')
@click.option('--limit', default=10, help='Maximum number of results')
def search(query: str, limit: int):
    """Search for books by title.

    QUERY: The search query
    """
    try:
        fetcher = GutenbergFetcher()
        click.echo(f"Searching for: {query}\n")

        books = fetcher.search_books(query, limit=limit)

        if not books:
            click.echo("No books found.")
            return

        click.echo(f"Found {len(books)} book(s):\n")
        for i, book in enumerate(books, 1):
            author_str = f" by {book.author}" if book.author else ""
            click.echo(f"{i}. [{book.book_id}] {book.title}{author_str}")

    except Exception as e:
        click.echo(f"❌ Error: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.option('--limit', default=20, help='Maximum number of books to list')
def list_books(limit: int):
    """List books currently in storage."""
    try:
        config = load_config()
        storage = R2Storage(config)

        click.echo("Fetching books from storage...\n")
        books = storage.list_books()

        if not books:
            click.echo("No books in storage.")
            return

        click.echo(f"Found {len(books)} book(s) in storage:\n")
        for i, book in enumerate(books[:limit], 1):
            title = book.get('title', 'Unknown')
            author = book.get('author', 'Unknown')
            book_id = book.get('book_id', 'N/A')
            words = book.get('word_count', 0)
            click.echo(f"{i}. [{book_id}] {title} by {author} (~{words:,} words)")

        if len(books) > limit:
            click.echo(f"\n... and {len(books) - limit} more (use --limit to see more)")

    except Exception as e:
        click.echo(f"❌ Error: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.argument('book_id', type=int)
def info(book_id: int):
    """Show detailed information about a book in storage.

    BOOK_ID: The Gutenberg book ID
    """
    try:
        config = load_config()
        storage = R2Storage(config)

        metadata = storage.get_book_metadata(book_id)

        click.echo(f"\nBook Information:")
        click.echo(f"  ID: {metadata.get('book_id')}")
        click.echo(f"  Title: {metadata.get('title')}")
        click.echo(f"  Author: {metadata.get('author')}")
        click.echo(f"  Words: {metadata.get('word_count', 0):,}")
        click.echo(f"  Characters: {metadata.get('character_count', 0):,}")
        click.echo(f"  Ingested: {metadata.get('ingested_at')}")
        click.echo(f"  Storage: {metadata.get('text_file')}")

    except Exception as e:
        click.echo(f"❌ Error: {e}", err=True)
        sys.exit(1)


def main():
    """Entry point for the CLI."""
    cli()


if __name__ == '__main__':
    main()
