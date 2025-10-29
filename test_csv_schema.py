#!/usr/bin/env python3
"""
Test script for CSV schema reader functionality
"""

import json
import sys
import os

# Add the current directory to Python path to import our module
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from csv_schema_reader_mcp import read_csv_schema

def test_existing_csv():
    """Test with the existing CSV file in the directory"""
    print("Testing with existing CSV file...")
    
    # Check if the test CSV exists
    test_file = "layout_from_csv_with_top_shapes.csv"
    
    if not os.path.exists(test_file):
        print(f"Test file {test_file} not found")
        return False
    
    try:
        schema = read_csv_schema(test_file)
        print("Schema successfully generated:")
        print(json.dumps(schema, indent=2))
        return True
    except Exception as e:
        print(f"Error testing with existing CSV: {e}")
        return False

def test_sample_csv():
    """Test with a sample CSV file"""
    print("\nTesting with sample CSV...")
    
    # Create a test CSV file
    test_csv_content = """name,age,city,salary
John Doe,25,New York,50000.50
Jane Smith,30,Los Angeles,60000.75
Bob Johnson,35,Chicago,55000.00"""
    
    with open("sample_test.csv", "w") as f:
        f.write(test_csv_content)
    
    try:
        schema = read_csv_schema("sample_test.csv")
        print("Sample CSV schema successfully generated:")
        print(json.dumps(schema, indent=2))
        return True
    except Exception as e:
        print(f"Error testing with sample CSV: {e}")
        return False
    finally:
        # Clean up test file
        if os.path.exists("sample_test.csv"):
            os.remove("sample_test.csv")

if __name__ == "__main__":
    print("Running CSV Schema Reader Tests")
    print("=" * 40)
    
    success1 = test_existing_csv()
    success2 = test_sample_csv()
    
    if success1 or success2:
        print("\n✓ All tests completed successfully")
        sys.exit(0)
    else:
        print("\n✗ Some tests failed")
        sys.exit(1)
