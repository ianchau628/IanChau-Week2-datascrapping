"""
Main pipeline script for data cleaning and validation.
Processes raw data, cleans it, validates it, and generates output files.
"""

import json
from typing import Dict, Any, List
from cleaner import clean_record
from validator import validate_records


def load_data(input_file: str) -> List[Dict[str, Any]]:
    """Load data from JSON file."""
    with open(input_file, 'r', encoding='utf-8') as f:
        return json.load(f)


def save_data(data: List[Dict[str, Any]], output_file: str):
    """Save data to JSON file."""
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def calculate_completeness(records: List[Dict[str, Any]], field: str) -> float:
    """Calculate completeness percentage for a field."""
    if not records:
        return 0.0
    
    non_empty_count = 0
    for record in records:
        if field in record and record[field] is not None:
            if isinstance(record[field], str) and record[field].strip():
                non_empty_count += 1
            elif not isinstance(record[field], str):
                non_empty_count += 1
    
    return (non_empty_count / len(records)) * 100


def generate_quality_report(original_records: List[Dict[str, Any]],
                           cleaned_records: List[Dict[str, Any]],
                           valid_records: List[Dict[str, Any]],
                           invalid_records: List[Dict[str, Any]],
                           validation_stats: Dict[str, Any],
                           output_file: str):
    """Generate quality report."""
    
    # Get all unique field names from all records
    all_fields = set()
    for record in cleaned_records:
        all_fields.update(record.keys())
    
    # Remove internal validation fields
    all_fields.discard('_validation_errors')
    
    report_lines = []
    report_lines.append("=" * 70)
    report_lines.append("DATA QUALITY REPORT")
    report_lines.append("=" * 70)
    report_lines.append("")
    
    # Summary Statistics
    report_lines.append("SUMMARY STATISTICS")
    report_lines.append("-" * 70)
    report_lines.append(f"Total records processed: {validation_stats['total_processed']}")
    report_lines.append(f"Valid records: {validation_stats['valid_count']}")
    report_lines.append(f"Invalid records: {validation_stats['invalid_count']}")
    
    if validation_stats['total_processed'] > 0:
        valid_percentage = (validation_stats['valid_count'] / validation_stats['total_processed']) * 100
        report_lines.append(f"Validation success rate: {valid_percentage:.2f}%")
    
    report_lines.append("")
    
    # Field Completeness
    report_lines.append("FIELD COMPLETENESS (Cleaned Data)")
    report_lines.append("-" * 70)
    
    # Sort fields for consistent output
    sorted_fields = sorted(all_fields)
    for field in sorted_fields:
        completeness = calculate_completeness(cleaned_records, field)
        report_lines.append(f"{field:30s}: {completeness:6.2f}%")
    
    report_lines.append("")
    
    # Common Validation Failures
    report_lines.append("COMMON VALIDATION FAILURES")
    report_lines.append("-" * 70)
    
    if validation_stats['validation_errors']:
        # Sort by count (descending)
        sorted_errors = sorted(
            validation_stats['validation_errors'].items(),
            key=lambda x: x[1],
            reverse=True
        )
        
        for error_type, count in sorted_errors:
            report_lines.append(f"{error_type:50s}: {count:3d} occurrences")
    else:
        report_lines.append("No validation errors found.")
    
    report_lines.append("")
    
    # Invalid Records Details
    if invalid_records:
        report_lines.append("INVALID RECORDS DETAILS")
        report_lines.append("-" * 70)
        
        for i, record in enumerate(invalid_records, 1):
            report_lines.append(f"\nRecord {i}:")
            if '_validation_errors' in record:
                for error in record['_validation_errors']:
                    report_lines.append(f"  - {error}")
            # Show a preview of the record
            preview_fields = ['title', 'url', 'content']
            for field in preview_fields:
                if field in record:
                    value = str(record[field])[:50]
                    if len(str(record[field])) > 50:
                        value += "..."
                    report_lines.append(f"  {field}: {value}")
    
    report_lines.append("")
    report_lines.append("=" * 70)
    
    # Write report to file
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write('\n'.join(report_lines))
    
    print(f"Quality report generated: {output_file}")


def main():
    """Main pipeline execution."""
    input_file = 'sample_data.json'
    cleaned_output_file = 'cleaned_output.json'
    quality_report_file = 'quality_report.txt'
    
    print("Starting data cleaning and validation pipeline...")
    print(f"Loading data from {input_file}...")
    
    # Load raw data
    raw_data = load_data(input_file)
    print(f"Loaded {len(raw_data)} records")
    
    # Clean data
    print("Cleaning data...")
    cleaned_data = [clean_record(record) for record in raw_data]
    print(f"Cleaned {len(cleaned_data)} records")
    
    # Validate data
    print("Validating data...")
    valid_records, invalid_records, validation_stats = validate_records(
        cleaned_data,
        required_fields=['title', 'content', 'url'],
        min_content_length=10
    )
    print(f"Validation complete: {validation_stats['valid_count']} valid, {validation_stats['invalid_count']} invalid")
    
    # Save cleaned output (only valid records)
    print(f"Saving cleaned output to {cleaned_output_file}...")
    save_data(valid_records, cleaned_output_file)
    print(f"Saved {len(valid_records)} valid records")
    
    # Generate quality report
    print(f"Generating quality report: {quality_report_file}...")
    generate_quality_report(
        raw_data,
        cleaned_data,
        valid_records,
        invalid_records,
        validation_stats,
        quality_report_file
    )
    
    print("\nPipeline completed successfully!")


if __name__ == '__main__':
    main()
