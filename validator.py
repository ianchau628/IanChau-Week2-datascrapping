"""
Data validation module for checking data quality.
Validates required fields, URL formats, content length, and flags invalid records.
"""

import re
from typing import Dict, Any, List, Tuple, Optional
from urllib.parse import urlparse


def validate_url(url: Any) -> Tuple[bool, Optional[str]]:
    """
    Validate URL format.
    
    Args:
        url: URL string to validate
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    if url is None:
        return False, "URL is missing"
    
    if not isinstance(url, str):
        return False, "URL must be a string"
    
    url = url.strip()
    
    if not url:
        return False, "URL is empty"
    
    try:
        result = urlparse(url)
        # Check if URL has at least scheme and netloc
        if not result.scheme or not result.netloc:
            return False, "Invalid URL format: missing scheme or domain"
        
        # Check for valid schemes
        valid_schemes = ['http', 'https', 'ftp']
        if result.scheme.lower() not in valid_schemes:
            return False, f"Invalid URL scheme: {result.scheme}"
        
        return True, None
    except Exception as e:
        return False, f"URL validation error: {str(e)}"


def validate_required_fields(record: Dict[str, Any], required_fields: List[str]) -> Tuple[bool, List[str]]:
    """
    Check for required fields in a record.
    
    Args:
        record: Dictionary containing data record
        required_fields: List of required field names
    
    Returns:
        Tuple of (is_valid, list_of_missing_fields)
    """
    missing_fields = []
    
    for field in required_fields:
        if field not in record:
            missing_fields.append(field)
        elif record[field] is None:
            missing_fields.append(field)
        elif isinstance(record[field], str) and not record[field].strip():
            missing_fields.append(field)
    
    is_valid = len(missing_fields) == 0
    return is_valid, missing_fields


def validate_content_length(content: Any, min_length: int = 10) -> Tuple[bool, Optional[str]]:
    """
    Check content length minimums.
    
    Args:
        content: Content string to validate
        min_length: Minimum required length
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    if content is None:
        return False, f"Content is missing"
    
    if not isinstance(content, str):
        return False, "Content must be a string"
    
    content = content.strip()
    
    if len(content) < min_length:
        return False, f"Content too short: {len(content)} characters (minimum: {min_length})"
    
    return True, None


def validate_record(record: Dict[str, Any], 
                   required_fields: List[str] = None,
                   min_content_length: int = 10) -> Tuple[bool, List[str]]:
    """
    Validate a single data record.
    
    Args:
        record: Dictionary containing data record
        required_fields: List of required field names (default: ['title', 'content', 'url'])
        min_content_length: Minimum content length (default: 10)
    
    Returns:
        Tuple of (is_valid, list_of_validation_errors)
    """
    if required_fields is None:
        required_fields = ['title', 'content', 'url']
    
    validation_errors = []
    
    # Check required fields
    is_valid_fields, missing_fields = validate_required_fields(record, required_fields)
    if not is_valid_fields:
        for field in missing_fields:
            validation_errors.append(f"Missing required field: {field}")
    
    # Validate URL if present
    if 'url' in record:
        url_valid, url_error = validate_url(record['url'])
        if not url_valid:
            validation_errors.append(f"URL validation failed: {url_error}")
    
    # Validate content length if present
    if 'content' in record:
        content_valid, content_error = validate_content_length(record['content'], min_content_length)
        if not content_valid:
            validation_errors.append(f"Content validation failed: {content_error}")
    
    # Validate title length if present (title should have minimum length too)
    if 'title' in record:
        title_valid, title_error = validate_content_length(record['title'], min_length=3)
        if not title_valid:
            validation_errors.append(f"Title validation failed: {title_error}")
    
    is_valid = len(validation_errors) == 0
    return is_valid, validation_errors


def validate_records(records: List[Dict[str, Any]], 
                    required_fields: List[str] = None,
                    min_content_length: int = 10) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], Dict[str, Any]]:
    """
    Validate multiple records and separate valid from invalid ones.
    
    Args:
        records: List of data records
        required_fields: List of required field names
        min_content_length: Minimum content length
    
    Returns:
        Tuple of (valid_records, invalid_records, validation_stats)
    """
    valid_records = []
    invalid_records = []
    validation_stats = {
        'total_processed': len(records),
        'valid_count': 0,
        'invalid_count': 0,
        'validation_errors': {}
    }
    
    for record in records:
        is_valid, errors = validate_record(record, required_fields, min_content_length)
        
        if is_valid:
            valid_records.append(record)
            validation_stats['valid_count'] += 1
        else:
            # Add validation errors to the record
            record_with_errors = record.copy()
            record_with_errors['_validation_errors'] = errors
            invalid_records.append(record_with_errors)
            validation_stats['invalid_count'] += 1
            
            # Track error types
            for error in errors:
                error_type = error.split(':')[0] if ':' in error else error
                validation_stats['validation_errors'][error_type] = \
                    validation_stats['validation_errors'].get(error_type, 0) + 1
    
    return valid_records, invalid_records, validation_stats
