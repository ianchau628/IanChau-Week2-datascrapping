"""
Data cleaning module for processing raw scraped data.
Handles whitespace removal, HTML artifact cleanup, encoding normalization,
date standardization, and special character handling.
"""

import re
import html
from datetime import datetime
from typing import Dict, Any, Optional


def remove_whitespace(text: str) -> str:
    """
    Remove extra whitespace from text.
    Normalizes multiple spaces to single space and strips leading/trailing whitespace.
    """
    if not isinstance(text, str):
        return text
    # Replace multiple whitespace with single space
    text = re.sub(r'\s+', ' ', text)
    # Strip leading and trailing whitespace
    return text.strip()


def clean_html_artifacts(text: str) -> str:
    """
    Remove HTML artifacts and decode HTML entities.
    """
    if not isinstance(text, str):
        return text
    # Decode HTML entities (e.g., &amp; -> &, &lt; -> <)
    text = html.unescape(text)
    # Remove common HTML tags
    text = re.sub(r'<[^>]+>', '', text)
    # Remove HTML comments
    text = re.sub(r'<!--.*?-->', '', text, flags=re.DOTALL)
    return text


def normalize_encoding(text: str) -> str:
    """
    Normalize text encoding to UTF-8.
    Handles common encoding issues.
    """
    if not isinstance(text, str):
        return text
    
    # Replace common encoding artifacts
    replacements = {
        '\u2018': "'",  # Left single quotation mark
        '\u2019': "'",  # Right single quotation mark
        '\u201C': '"',  # Left double quotation mark
        '\u201D': '"',  # Right double quotation mark
        '\u2013': '-',  # En dash
        '\u2014': '--', # Em dash
        '\u2026': '...', # Ellipsis
        '\u00A0': ' ',  # Non-breaking space
    }
    
    for old, new in replacements.items():
        text = text.replace(old, new)
    
    # Try to encode/decode to ensure UTF-8
    try:
        text = text.encode('utf-8', errors='replace').decode('utf-8')
    except (UnicodeEncodeError, UnicodeDecodeError):
        # If encoding fails, replace problematic characters
        text = text.encode('ascii', errors='replace').decode('ascii')
    
    return text


def standardize_date(date_value: Any, formats: Optional[list] = None) -> Optional[str]:
    """
    Standardize date formats to ISO format (YYYY-MM-DD).
    
    Args:
        date_value: Date value (string, datetime object, or None)
        formats: Optional list of date formats to try parsing
    
    Returns:
        ISO formatted date string (YYYY-MM-DD) or None if parsing fails
    """
    if date_value is None:
        return None
    
    # If already a datetime object
    if isinstance(date_value, datetime):
        return date_value.strftime('%Y-%m-%d')
    
    if not isinstance(date_value, str):
        return None
    
    # Remove extra whitespace
    date_value = date_value.strip()
    
    if not date_value:
        return None
    
    # Try ISO 8601 format first (handles formats like 2026-01-31T10:00:00Z)
    try:
        # Handle 'Z' timezone indicator by replacing it with +00:00
        iso_date = date_value.replace('Z', '+00:00') if date_value.endswith('Z') else date_value
        dt = datetime.fromisoformat(iso_date)
        return dt.strftime('%Y-%m-%d')
    except (ValueError, AttributeError):
        pass  # Fall through to format list
    
    # Default date formats to try
    if formats is None:
        formats = [
            '%Y-%m-%d',
            '%Y/%m/%d',
            '%d-%m-%Y',
            '%d/%m/%Y',
            '%m-%d-%Y',
            '%m/%d/%Y',
            '%Y-%m-%d %H:%M:%S',
            '%Y/%m/%d %H:%M:%S',
            '%d-%m-%Y %H:%M:%S',
            '%d/%m/%Y %H:%M:%S',
            '%Y-%m-%dT%H:%M:%S',  # ISO 8601 with T separator
            '%Y-%m-%dT%H:%M:%SZ',  # ISO 8601 with T and Z
            '%B %d, %Y',
            '%b %d, %Y',
            '%d %B %Y',
            '%d %b %Y',
        ]
    
    # Try parsing with each format
    for fmt in formats:
        try:
            dt = datetime.strptime(date_value, fmt)
            return dt.strftime('%Y-%m-%d')
        except ValueError:
            continue
    
    # If all formats fail, return None
    return None


def handle_special_characters(text: str) -> str:
    """
    Handle special characters appropriately.
    Removes or replaces problematic special characters while preserving readability.
    """
    if not isinstance(text, str):
        return text
    
    # Remove control characters except newlines and tabs
    text = re.sub(r'[\x00-\x08\x0B-\x0C\x0E-\x1F\x7F]', '', text)
    
    # Replace zero-width characters
    text = re.sub(r'[\u200B-\u200D\uFEFF]', '', text)
    
    # Normalize line breaks
    text = re.sub(r'\r\n', '\n', text)
    text = re.sub(r'\r', '\n', text)
    
    return text


def clean_text_field(text: Any) -> str:
    """
    Comprehensive text cleaning function.
    Applies all text cleaning operations in sequence.
    """
    if text is None:
        return ""
    
    if not isinstance(text, str):
        text = str(text)
    
    # Apply cleaning operations in order
    text = clean_html_artifacts(text)
    text = normalize_encoding(text)
    text = handle_special_characters(text)
    text = remove_whitespace(text)
    
    return text


def clean_record(record: Dict[str, Any]) -> Dict[str, Any]:
    """
    Clean a single data record.
    
    Args:
        record: Dictionary containing raw data record
    
    Returns:
        Dictionary with cleaned data
    """
    cleaned = {}
    
    for key, value in record.items():
        if key == 'date' or key == 'published_date' or key == 'created_at':
            # Handle date fields
            cleaned[key] = standardize_date(value)
        elif isinstance(value, str):
            # Clean text fields
            cleaned[key] = clean_text_field(value)
        elif isinstance(value, dict):
            # Recursively clean nested dictionaries
            cleaned[key] = clean_record(value)
        elif isinstance(value, list):
            # Clean list items
            cleaned[key] = [
                clean_record(item) if isinstance(item, dict) else clean_text_field(item) if isinstance(item, str) else item
                for item in value
            ]
        else:
            # Keep other types as-is
            cleaned[key] = value
    
    return cleaned
