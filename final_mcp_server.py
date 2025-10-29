#!/usr/bin/env python3
"""
Final MCP Server implementation using proper @mcp.tool() decorator
This server provides a tool to analyze CSV files and extract their schema information.
"""

import asyncio
import sys
import json
import csv
import logging
from pathlib import Path
from typing import Dict, List, Any

# Import MCP SDK components properly
try:
    from mcp.server import Server
    from mcp.types import ToolDefinition, ToolCall, ToolResult
    from mcp.server.stdio import stdio_server
    import mcp
except ImportError as e:
    print(f"MCP SDK not available: {e}")
    # Fall back to basic implementation
    pass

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

# Main function to run the server
async def main():
    """Main function to start the MCP server with proper tool registration."""
    
    # Create MCP server
    server = Server("csv-schema-reader")
    
    # Define the tool using @server.tool decorator
    @server.tool()
    async def read_csv_schema_tool(file_path: str) -> Dict[str, Any]:
        """
        Read CSV file schema and return it as JSON.
        
        Args:
            file_path (str): Path to the CSV file
            
        Returns:
            Dict[str, Any]: JSON schema of the CSV file
        """
        return read_csv_schema(file_path)
    
    # Start the server using stdio (for MCP framework compatibility)
    async with stdio_server() as (read, write):
        await server.run(read, write)

# Fallback for direct execution
def run_fallback():
    """Fallback function for direct execution."""
    if len(sys.argv) > 1 and sys.argv[1] == "--test":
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
        # Normal operation - this would be called by MCP framework
        print("CSV Schema Reader MCP Server")
        print("Usage: python final_mcp_server.py --test")

if __name__ == "__main__":
    # Check if we're running in MCP framework context (via stdio)
    if sys.stdin.isatty() and sys.stdout.isatty():
        # Direct execution mode
        run_fallback()
    else:
        # Run as MCP server
        try:
            asyncio.run(main())
        except Exception as e:
            print(f"Error running MCP server: {e}")
            run_fallback()
