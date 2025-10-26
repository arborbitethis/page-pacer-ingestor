"""Text cleaning utilities for Project Gutenberg books."""

import re
from typing import Optional


class TextCleaner:
    """Cleans and preprocesses text from Project Gutenberg books."""

    # Common Gutenberg headers and footers markers
    START_MARKERS = [
        r'\*\*\* START OF (THE|THIS) PROJECT GUTENBERG EBOOK .+ \*\*\*',
        r'\*\*\*START OF (THE|THIS) PROJECT GUTENBERG EBOOK .+ \*\*\*',
        r'START OF (THE|THIS) PROJECT GUTENBERG EBOOK',
    ]

    END_MARKERS = [
        r'\*\*\* END OF (THE|THIS) PROJECT GUTENBERG EBOOK .+ \*\*\*',
        r'\*\*\*END OF (THE|THIS) PROJECT GUTENBERG EBOOK .+ \*\*\*',
        r'END OF (THE|THIS) PROJECT GUTENBERG EBOOK',
    ]

    @staticmethod
    def remove_gutenberg_header(text: str) -> str:
        """Remove Project Gutenberg header.

        Args:
            text: The raw book text.

        Returns:
            Text with header removed.
        """
        for pattern in TextCleaner.START_MARKERS:
            match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)
            if match:
                # Keep everything after the marker
                return text[match.end():].lstrip('\n\r ')

        # If no marker found, return original text
        return text

    @staticmethod
    def remove_gutenberg_footer(text: str) -> str:
        """Remove Project Gutenberg footer.

        Args:
            text: The book text.

        Returns:
            Text with footer removed.
        """
        for pattern in TextCleaner.END_MARKERS:
            match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)
            if match:
                # Keep everything before the marker
                return text[:match.start()].rstrip('\n\r ')

        # If no marker found, return original text
        return text

    @staticmethod
    def normalize_whitespace(text: str) -> str:
        """Normalize whitespace in text.

        Args:
            text: The text to normalize.

        Returns:
            Text with normalized whitespace.
        """
        # Replace multiple blank lines with at most 2 newlines
        text = re.sub(r'\n\s*\n\s*\n+', '\n\n', text)

        # Normalize line endings
        text = text.replace('\r\n', '\n').replace('\r', '\n')

        # Remove trailing whitespace from lines
        text = '\n'.join(line.rstrip() for line in text.split('\n'))

        # Remove leading/trailing whitespace from entire text
        text = text.strip()

        return text

    @staticmethod
    def clean(text: str,
              remove_header: bool = True,
              remove_footer: bool = True,
              normalize_ws: bool = True) -> str:
        """Clean Project Gutenberg book text.

        Args:
            text: The raw book text.
            remove_header: Whether to remove the Gutenberg header.
            remove_footer: Whether to remove the Gutenberg footer.
            normalize_ws: Whether to normalize whitespace.

        Returns:
            Cleaned text.
        """
        if remove_header:
            text = TextCleaner.remove_gutenberg_header(text)

        if remove_footer:
            text = TextCleaner.remove_gutenberg_footer(text)

        if normalize_ws:
            text = TextCleaner.normalize_whitespace(text)

        return text

    @staticmethod
    def get_word_count(text: str) -> int:
        """Get approximate word count of text.

        Args:
            text: The text to count.

        Returns:
            Number of words.
        """
        return len(re.findall(r'\b\w+\b', text))
