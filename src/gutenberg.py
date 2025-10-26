"""Project Gutenberg book fetcher."""

import re
import requests
from typing import Optional, List, Dict
from bs4 import BeautifulSoup


class GutenbergBook:
    """Represents a Project Gutenberg book."""

    def __init__(self, book_id: int, title: str, author: str = ""):
        self.book_id = book_id
        self.title = title
        self.author = author

    def __repr__(self):
        return f"GutenbergBook(id={self.book_id}, title='{self.title}', author='{self.author}')"


class GutenbergFetcher:
    """Fetches books from Project Gutenberg."""

    BASE_URL = "https://www.gutenberg.org"
    GUTENDEX_API = "https://gutendex.com"

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Page-Pacer-Ingestor/0.1.0 (Educational purposes)'
        })

    def search_books(self, title: str, limit: int = 10) -> List[GutenbergBook]:
        """Search for books by title using Gutendex API.

        Args:
            title: The book title to search for.
            limit: Maximum number of results to return.

        Returns:
            List of GutenbergBook objects matching the search.
        """
        try:
            # Use Gutendex API for searching
            params = {'search': title}
            response = self.session.get(
                f"{self.GUTENDEX_API}/books/",
                params=params,
                timeout=30
            )
            response.raise_for_status()
            data = response.json()

            books = []
            for result in data.get('results', [])[:limit]:
                book_id = result.get('id')
                book_title = result.get('title', 'Unknown')

                # Extract author names
                authors = result.get('authors', [])
                author_name = authors[0].get('name', '') if authors else ''

                if book_id:
                    books.append(GutenbergBook(book_id, book_title, author_name))

            return books

        except requests.RequestException as e:
            raise Exception(f"Failed to search Gutenberg via Gutendex: {e}")
        except (KeyError, ValueError) as e:
            raise Exception(f"Failed to parse search results: {e}")

    def download_book(self, book_id: int) -> str:
        """Download a book's text content by ID.

        Args:
            book_id: The Project Gutenberg book ID.

        Returns:
            The raw text content of the book.

        Raises:
            Exception: If the book cannot be downloaded.
        """
        # Try multiple URL patterns
        urls = [
            f"{self.BASE_URL}/files/{book_id}/{book_id}-0.txt",
            f"{self.BASE_URL}/files/{book_id}/{book_id}.txt",
            f"{self.BASE_URL}/ebooks/{book_id}.txt.utf-8",
        ]

        last_error = None
        for url in urls:
            try:
                response = self.session.get(url, timeout=30)
                if response.status_code == 200:
                    # Try to decode as UTF-8, fall back to latin-1
                    try:
                        return response.content.decode('utf-8')
                    except UnicodeDecodeError:
                        return response.content.decode('latin-1')
            except requests.RequestException as e:
                last_error = e
                continue

        raise Exception(
            f"Failed to download book {book_id} from any URL. Last error: {last_error}"
        )

    def get_book_by_title(self, title: str) -> Optional[GutenbergBook]:
        """Search for a book and return the first match.

        Args:
            title: The book title to search for.

        Returns:
            The first matching GutenbergBook, or None if not found.
        """
        books = self.search_books(title, limit=1)
        return books[0] if books else None
