# Page Pacer Ingestor

A Python tool for ingesting public domain books from Project Gutenberg and storing them in Cloudflare R2 (blob storage).

## Features

- Search Project Gutenberg by book title
- Download books in plain text format
- Clean text by removing Gutenberg headers/footers
- Upload to Cloudflare R2 with metadata
- List and manage ingested books
- CLI interface for easy usage

## Prerequisites

- Python 3.8 or higher
- Cloudflare R2 account with:
  - Access Key ID
  - Secret Access Key
  - Bucket created
  - Account ID

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd page-pacer-ingestor
```

2. Create a virtual environment (recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure environment variables:
```bash
cp .env.example .env
# Edit .env with your Cloudflare R2 credentials
```

## Configuration

Edit the `.env` file with your Cloudflare R2 credentials:

```env
R2_ACCOUNT_ID=your_account_id
R2_ACCESS_KEY_ID=your_access_key_id
R2_SECRET_ACCESS_KEY=your_secret_access_key
R2_BUCKET_NAME=your_bucket_name
R2_ENDPOINT_URL=https://<account_id>.r2.cloudflarestorage.com
```

### Getting Cloudflare R2 Credentials

1. Log in to your Cloudflare dashboard
2. Navigate to R2 Object Storage
3. Create a bucket (if you haven't already)
4. Go to "Manage R2 API Tokens"
5. Create an API token with read/write permissions
6. Note your Account ID from the R2 overview page

## Usage

The tool provides several commands:

### Ingest a Book by Title

Search for a book by title and ingest it:

```bash
python ingest.py ingest "Pride and Prejudice"
```

### Ingest a Book by ID

If you know the Gutenberg book ID:

```bash
python ingest.py ingest "Pride and Prejudice" --book-id 1342
```

### Search for Books

Search Project Gutenberg without ingesting:

```bash
python ingest.py search "Shakespeare"
python ingest.py search "Moby Dick" --limit 5
```

### List Ingested Books

View books already in your R2 storage:

```bash
python ingest.py list-books
python ingest.py list-books --limit 50
```

### Get Book Information

View detailed metadata for a specific book:

```bash
python ingest.py info 1342
```

### Additional Options

- `--skip-if-exists`: Skip ingestion if book already exists in storage
- `--no-clean`: Keep Gutenberg headers and footers (don't clean text)

Example:
```bash
python ingest.py ingest "Frankenstein" --skip-if-exists
```

## Storage Structure

Books are stored in R2 with the following structure:

```
books/
  {book_id}/
    {sanitized_title}.txt       # The cleaned book text
    metadata.json               # Book metadata
```

### Metadata Format

Each book includes a JSON metadata file:

```json
{
  "book_id": 1342,
  "title": "Pride and Prejudice",
  "author": "Jane Austen",
  "ingested_at": "2025-10-26T18:00:00.000000",
  "word_count": 122500,
  "character_count": 726000,
  "text_file": "books/1342/pride_and_prejudice.txt"
}
```

## Project Structure

```
page-pacer-ingestor/
├── src/
│   ├── __init__.py           # Package initialization
│   ├── config.py             # Configuration management
│   ├── gutenberg.py          # Project Gutenberg fetcher
│   ├── text_cleaner.py       # Text cleaning utilities
│   ├── storage.py            # Cloudflare R2 integration
│   └── ingest.py             # Main CLI application
├── ingest.py                 # Entry point script
├── requirements.txt          # Python dependencies
├── .env.example             # Environment template
├── .gitignore               # Git ignore rules
└── README.md                # This file
```

## Text Cleaning

The tool automatically cleans Project Gutenberg texts by:

1. Removing Gutenberg license headers
2. Removing Gutenberg license footers
3. Normalizing whitespace
4. Removing trailing spaces
5. Standardizing line endings

You can skip cleaning with the `--no-clean` flag if you want to preserve the original text.

## Error Handling

The tool handles common errors gracefully:

- Missing configuration: Clear error messages about missing env variables
- Book not found: Suggests checking the title or using search
- Network errors: Retries with different URL patterns for downloads
- R2 upload failures: Detailed error messages from boto3

## Development

### Running Tests

```bash
# Install development dependencies
pip install pytest pytest-cov

# Run tests (when implemented)
pytest
```

### Code Structure

- `config.py`: Environment configuration and validation
- `gutenberg.py`: Project Gutenberg API/scraping logic
- `text_cleaner.py`: Text processing and cleaning
- `storage.py`: R2 storage operations using boto3
- `ingest.py`: CLI interface using Click

## Troubleshooting

### "Missing required environment variables"

Ensure your `.env` file exists and contains all required variables. Copy from `.env.example` if needed.

### "Failed to download book"

- Check your internet connection
- Verify the book ID exists on Project Gutenberg
- Some books may not be available in plain text format

### "Failed to upload book to R2"

- Verify your R2 credentials are correct
- Ensure your API token has write permissions
- Check that the bucket exists and is accessible

### Rate Limiting and Network Access

Project Gutenberg asks that automated tools be respectful. The tool includes appropriate delays and user agent headers. Avoid running mass ingestion jobs too frequently.

**Note**: Some networks or environments may experience 403 Forbidden errors when accessing Project Gutenberg or Gutendex APIs due to bot protection or IP restrictions. If you encounter these issues:

- Run the tool from a different network
- Add delays between requests
- Consider using a VPN if your IP range is blocked
- For direct book downloads, you can use the `--book-id` flag if you know the specific Gutenberg book ID

## License

This project is for educational purposes. All books from Project Gutenberg are in the public domain in the United States.

## Contributing

Contributions welcome! Please feel free to submit pull requests or open issues.

## Acknowledgments

- [Project Gutenberg](https://www.gutenberg.org/) for providing free access to public domain books
- [Cloudflare R2](https://www.cloudflare.com/products/r2/) for S3-compatible object storage