#!/usr/bin/env python3
"""
MCP Server for reading CSV file schema and returning it as JSON.
This server provides a tool to analyze CSV files and extract their schema information.
"""

import sys
import json
import csv
import logging
from pathlib import Path
from typing import Dict, List, Any

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='[%(levelname)s] %(asctime)s - %(message)s',
)

def read_csv_schema(file_path: str) -> Dict[str, Any]:
    """
    Read CSV file schema and return it as JSON.
    
    Args:
        file_path (str): Path to the CSV file
        
    Returns:
        Dict[str, Any]: JSON schema of the CSV file
    """
    logging.info(f"[CSV_SCHEMA] Reading schema from: {file_path}")
    
    try:
        # Check if file exists
        if not Path(file_path).exists():
            raise FileNotFoundError(f"CSV file not found: {file_path}")
        
        # Read the CSV file
        with open(file_path, 'r', newline='', encoding='utf-8') as csvfile:
            # Read first few rows to determine schema
            reader = csv.reader(csvfile)
            
            # Get header row
            try:
                header = next(reader)
            except StopIteration:
                raise ValueError("CSV file is empty")
            
            # Read sample data rows for schema analysis
            sample_rows = []
            for i, row in enumerate(reader):
                if i >= 5:  # Only read first 5 sample rows
                    break
                sample_rows.append(row)
            
            # Determine column types based on first sample row
            column_types = []
            if sample_rows:
                first_row = sample_rows[0]
                for i, value in enumerate(first_row):
                    # Try to determine type
                    if value == "":
                        column_types.append("empty")
                    elif value.isdigit():
                        column_types.append("integer")
                    elif is_float(value):
                        column_types.append("float")
                    else:
                        column_types.append("string")
            else:
                # If no sample data, assume all strings
                column_types = ["string"] * len(header)
            
            # Build schema
            schema = {
                "file_path": file_path,
                "column_count": len(header),
                "row_count": 1 + len(sample_rows),  # Header + sample rows
                "columns": [
                    {
                        "name": col_name,
                        "index": i,
                        "type": column_types[i] if i < len(column_types) else "string"
                    }
                    for i, col_name in enumerate(header)
                ],
                "sample_data": sample_rows[:3]  # Return first 3 sample rows
            }
            
            logging.info(f"[CSV_SCHEMA] Successfully analyzed CSV with {len(header)} columns")
            return schema
            
    except Exception as e:
        logging.error(f"[CSV_SCHEMA] Error reading CSV file: {e}")
        raise

def is_float(value: str) -> bool:
    """
    Check if a string value can be converted to float.
    
    Args:
        value (str): String to check
        
    Returns:
        bool: True if value can be converted to float
    """
    try:
        float(value)
        return True
    except ValueError:
        return False

def main():
    """Main function to handle command line arguments and MCP server operations."""
    # Check if we're running in MCP mode (via stdin)
    if not sys.stdin.isatty():
        # This is the MCP server mode - read from stdin
        try:
            input_data = sys.stdin.read().strip()
            if input_data:
                # Parse the JSON input from MCP
                try:
                    request = json.loads(input_data)
                except json.JSONDecodeError as e:
                    error_response = {
                        "jsonrpc": "2.0",
                        "id": 1,
                        "error": {
                            "code": -32700,
                            "message": f"Parse error: {str(e)}"
                        }
                    }
                    print(json.dumps(error_response))
                    return
                
                # Handle the tool call
                if 'method' in request and request['method'] == 'tools/call':
                    tool_name = request.get('params', {}).get('toolName')
                    if tool_name == 'read_csv_schema':
                        args = request.get('params', {}).get('arguments', {})
                        file_path = args.get('file_path')
                        
                        if not file_path:
                            error_response = {
                                "jsonrpc": "2.0",
                                "id": request.get('id', 1),
                                "error": {
                                    "code": -32602,
                                    "message": "Missing required argument: file_path"
                                }
                            }
                            print(json.dumps(error_response))
                            return
                        
                        try:
                            schema = read_csv_schema(file_path)
                            
                            # Return result as JSON-RPC response
                            result = {
                                "jsonrpc": "2.0",
                                "id": request.get('id', 1),
                                "result": schema
                            }
                            print(json.dumps(result))
                            return
                        except Exception as e:
                            error_response = {
                                "jsonrpc": "2.0",
                                "id": request.get('id', 1),
                                "error": {
                                    "code": -32603,
                                    "message": f"Internal error: {str(e)}"
                                }
                            }
                            print(json.dumps(error_response))
                            return
                        
            # If we get here, it's not a proper MCP request
            print("CSV Schema Reader MCP Server")
            print("Usage: This tool is designed to work with MCP framework")
        except Exception as e:
            # Safely handle error response without assuming request exists
            error_response = {
                "jsonrpc": "2.0",
                "id": 1,
                "error": {
                    "code": -32602,
                    "message": str(e)
                }
            }
            print(json.dumps(error_response))
    elif len(sys.argv) > 1 and sys.argv[1] == "--test":
        # Test the function with sample data
        logging.info("[TEST] Running tests...")
        
        # Create a test CSV file for testing
        test_csv_content = """name,age,city,salary
John Doe,25,New York,50000.50
Jane Smith,30,Los Angeles,60000.75
Bob Johnson,35,Chicago,55000.00"""
        
        with open("test_sample.csv", "w") as f:
            f.write(test_csv_content)
        
        try:
            schema = read_csv_schema("test_sample.csv")
            print(json.dumps(schema, indent=2))
            logging.info("[TEST] Test completed successfully")
        except Exception as e:
            logging.error(f"[TEST] Test failed: {e}")
        finally:
            # Clean up test file
            import os
            if os.path.exists("test_sample.csv"):
                os.remove("test_sample.csv")
    else:
        # Normal operation - this would be called by MCP
        print("CSV Schema Reader MCP Server")
        print("Usage: python csv_schema_reader_mcp.py --test")

if __name__ == "__main__":
    main()
