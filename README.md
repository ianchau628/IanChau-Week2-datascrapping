# Data Cleaning and Validation Pipeline

A Python-based data cleaning and validation pipeline that processes raw scraped data into clean, structured output with comprehensive quality reporting.

## Overview

This pipeline implements a complete data processing workflow that:
- Cleans raw data by removing HTML artifacts, normalizing encoding, standardizing dates, and handling special characters
- Validates data quality by checking required fields, URL formats, and content length requirements
- Generates detailed quality reports with statistics and validation failure analysis

## Project Structure

```
Assignment 1/
├── cleaner.py              # Data cleaning implementation
├── validator.py            # Validation implementation
├── pipeline.py             # Main pipeline script
├── sample_data.json        # Sample input data
├── cleaned_output.json     # Cleaned and validated output
├── quality_report.txt      # Generated quality report
├── README.md               # Documentation
└── prompt-log.md           # Development process log
```

## Files

- `cleaner.py` - Data cleaning functions for text normalization, HTML removal, date standardization, and encoding handling
- `validator.py` - Validation functions for checking data quality, required fields, URL formats, and content length
- `pipeline.py` - Main pipeline script that orchestrates cleaning, validation, and report generation
- `sample_data.json` - Sample input data with various edge cases for testing
- `cleaned_output.json` - Output file containing only validated and cleaned records
- `quality_report.txt` - Generated quality report with statistics and validation details

## Usage

1. Prepare your input data in JSON format (array of records) as `sample_data.json`
2. Run the pipeline:
   ```bash
   python pipeline.py
   ```

The pipeline will:
- Load data from `sample_data.json`
- Clean all records using functions from `cleaner.py`
- Validate cleaned records using rules from `validator.py`
- Save valid records to `cleaned_output.json`
- Generate quality report in `quality_report.txt`

## Data Cleaning Features

- **Whitespace Removal**: Normalizes multiple spaces to single space, trims leading/trailing whitespace
- **HTML Artifact Removal**: Decodes HTML entities and removes HTML tags
- **Encoding Normalization**: Converts special characters (smart quotes, em dashes) to standard equivalents, ensures UTF-8 encoding
- **Date Standardization**: Converts various date formats to ISO format (YYYY-MM-DD)
- **Special Character Handling**: Removes control characters and normalizes line breaks

## Validation Rules

- **Required Fields**: Checks for presence of `title`, `content`, and `url` fields
- **URL Validation**: Validates URL format, scheme (http/https/ftp), and domain presence
- **Content Length**: Ensures minimum content length (default: 10 characters)
- **Title Length**: Ensures minimum title length (default: 3 characters)

## Quality Report Contents

The generated quality report includes:
- Total records processed
- Valid vs. invalid record counts
- Validation success rate
- Field completeness percentages
- Common validation failure types and counts
- Detailed breakdown of invalid records with error messages

## Example Output

After running the pipeline on `sample_data.json`:
- 15 records processed
- 10 valid records saved to `cleaned_output.json`
- 5 invalid records flagged with specific validation errors
- Quality report generated in `quality_report.txt` with completeness metrics and failure analysis

## Requirements

- Python 3.6+
- Standard library only (no external dependencies)
