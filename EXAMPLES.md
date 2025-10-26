# Usage Examples

This document provides practical examples of using the Page Pacer Ingestor tool.

## Setup

First, ensure you've configured your `.env` file with Cloudflare R2 credentials:

```bash
cp .env.example .env
# Edit .env with your credentials
```

Activate the virtual environment:

```bash
source venv/bin/activate
```

## Example 1: Search for a Book

Search for books matching a title:

```bash
python ingest.py search "Frankenstein"
```

Expected output:
```
Searching for: Frankenstein

Found 5 book(s):

1. [84] Frankenstein; Or, The Modern Prometheus by Shelley, Mary Wollstonecraft
2. [41445] Frankenstein; Or, The Modern Prometheus by Shelley, Mary Wollstonecraft
3. [18247] Frankenstein by Shelley, Mary Wollstonecraft
...
```

## Example 2: Ingest a Book by Title

Ingest the first matching book for a title:

```bash
python ingest.py ingest "Frankenstein"
```

Expected output:
```
Loading configuration...
Searching for: Frankenstein
Found: Frankenstein; Or, The Modern Prometheus by Shelley, Mary Wollstonecraft (ID: 84)
Downloading book...
Downloaded 448,821 characters
Cleaning text...
Cleaned text: ~78,098 words
Uploading to Cloudflare R2...
✓ Successfully ingested book to: books/84/frankenstein_or_the_modern_prometheus.txt
```

## Example 3: Ingest by Book ID

If you already know the Gutenberg book ID:

```bash
python ingest.py ingest "Pride and Prejudice" --book-id 1342
```

This bypasses the search step and directly downloads book #1342.

## Example 4: Skip If Book Exists

Avoid re-ingesting books that are already in storage:

```bash
python ingest.py ingest "Dracula" --skip-if-exists
```

## Example 5: Keep Original Formatting

Preserve Gutenberg headers and footers:

```bash
python ingest.py ingest "Moby Dick" --no-clean
```

## Example 6: List All Ingested Books

View what's currently in your R2 storage:

```bash
python ingest.py list-books
```

Expected output:
```
Fetching books from storage...

Found 3 book(s) in storage:

1. [84] Frankenstein; Or, The Modern Prometheus by Shelley, Mary Wollstonecraft (~78,098 words)
2. [1342] Pride and Prejudice by Austen, Jane (~122,500 words)
3. [345] Dracula by Stoker, Bram (~164,200 words)
```

## Example 7: Get Detailed Book Information

View detailed metadata for a specific book:

```bash
python ingest.py info 84
```

Expected output:
```
Book Information:
  ID: 84
  Title: Frankenstein; Or, The Modern Prometheus
  Author: Shelley, Mary Wollstonecraft
  Words: 78,098
  Characters: 441,520
  Ingested: 2025-10-26T18:30:00.000000
  Storage: books/84/frankenstein_or_the_modern_prometheus.txt
```

## Example 8: Batch Ingestion Script

Create a simple bash script to ingest multiple books:

```bash
#!/bin/bash
# ingest-classics.sh

books=(
  "Pride and Prejudice"
  "Frankenstein"
  "Dracula"
  "The Adventures of Sherlock Holmes"
  "Alice's Adventures in Wonderland"
)

for book in "${books[@]}"; do
  echo "Processing: $book"
  python ingest.py ingest "$book" --skip-if-exists
  sleep 5  # Be respectful to Project Gutenberg
done
```

Run it:
```bash
chmod +x ingest-classics.sh
./ingest-classics.sh
```

## Example 9: Using with Python Script

You can also use the modules directly in your own Python scripts:

```python
from src.config import load_config
from src.gutenberg import GutenbergFetcher
from src.text_cleaner import TextCleaner
from src.storage import R2Storage

# Initialize
config = load_config()
fetcher = GutenbergFetcher()
storage = R2Storage(config)

# Search for a book
books = fetcher.search_books("The Time Machine")
if books:
    book = books[0]

    # Download and clean
    raw_text = fetcher.download_book(book.book_id)
    clean_text = TextCleaner.clean(raw_text)

    # Upload to R2
    storage.upload_book(
        book_id=book.book_id,
        title=book.title,
        author=book.author,
        content=clean_text
    )
    print(f"Ingested: {book.title}")
```

## Common Book IDs

Here are some popular Project Gutenberg book IDs for quick testing:

- 84 - Frankenstein by Mary Shelley
- 1342 - Pride and Prejudice by Jane Austen
- 345 - Dracula by Bram Stoker
- 1661 - The Adventures of Sherlock Holmes by Arthur Conan Doyle
- 11 - Alice's Adventures in Wonderland by Lewis Carroll
- 1952 - The Yellow Wallpaper by Charlotte Perkins Gilman
- 76 - Adventures of Huckleberry Finn by Mark Twain
- 2701 - Moby Dick by Herman Melville
- 98 - A Tale of Two Cities by Charles Dickens
- 1080 - A Modest Proposal by Jonathan Swift

## Notes

- Always respect Project Gutenberg's servers by adding delays between requests
- The tool automatically retries failed downloads with different URL patterns
- Metadata is stored alongside the text files in R2 for easy reference
- Use `--skip-if-exists` to avoid duplicate uploads and save bandwidth
