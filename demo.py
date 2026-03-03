#!/usr/bin/env python
"""
Demo script showing how to use yamale-forms programmatically.

This demonstrates:
1. Creating the Flask app
2. Making requests to parse schemas
3. Validating data against schemas
"""
import json
import requests
import time
import subprocess
import sys


def demo():
    """Run a demonstration of the yamale-forms API."""
    base_url = "http://127.0.0.1:5000"
    
    print("=" * 60)
    print("Yamale Forms - API Demo")
    print("=" * 60)
    print()
    
    # Example schema
    schema = """name: str()
age: int()
email: str()
active: bool(required=False)
hobbies: list(str(), required=False)
rating: num()"""
    
    print("1. Example Yamale Schema:")
    print("-" * 40)
    print(schema)
    print()
    
    # Parse schema
    print("2. Parsing Schema...")
    print("-" * 40)
    response = requests.post(
        f"{base_url}/parse-schema",
        json={"schema": schema}
    )
    
    if response.status_code == 200:
        fields = response.json()['fields']
        print(f"✓ Found {len(fields)} fields:")
        for field in fields:
            required = "required" if field['required'] else "optional"
            is_list = " (list)" if field['is_list'] else ""
            print(f"  - {field['name']}: {field['type']} ({required}){is_list}")
    else:
        print(f"✗ Error: {response.json()}")
        return
    
    print()
    
    # Example valid data
    data = {
        "name": "Alice Johnson",
        "age": 28,
        "email": "alice@example.com",
        "active": True,
        "hobbies": ["reading", "hiking", "coding"],
        "rating": 4.8
    }
    
    print("3. Example Valid Data:")
    print("-" * 40)
    print(json.dumps(data, indent=2))
    print()
    
    # Validate data
    print("4. Validating Data Against Schema...")
    print("-" * 40)
    response = requests.post(
        f"{base_url}/validate",
        json={"schema": schema, "data": data}
    )
    
    if response.status_code == 200:
        result = response.json()
        if result['valid']:
            print("✓ Data is valid!")
            print("\nGenerated Python Dictionary:")
            print(json.dumps(result['data'], indent=2))
        else:
            print(f"✗ Validation failed: {result['error']}")
    else:
        print(f"✗ Error: {response.json()}")
    
    print()
    
    # Example invalid data
    invalid_data = {
        "name": "Bob Smith",
        "age": "not a number",  # Invalid: should be int
        "email": "bob@example.com",
        "rating": 3.5
    }
    
    print("5. Example Invalid Data (age is string instead of int):")
    print("-" * 40)
    print(json.dumps(invalid_data, indent=2))
    print()
    
    print("6. Validating Invalid Data...")
    print("-" * 40)
    response = requests.post(
        f"{base_url}/validate",
        json={"schema": schema, "data": invalid_data}
    )
    
    if response.status_code == 400:
        result = response.json()
        print(f"✗ Validation failed (as expected):")
        print(f"   {result['error']}")
    else:
        print("Unexpected: data was valid")
    
    print()
    print("=" * 60)
    print("Demo Complete!")
    print("=" * 60)
    print()
    print("Open http://127.0.0.1:5000 in your browser to try the web interface!")


if __name__ == "__main__":
    try:
        demo()
    except requests.exceptions.ConnectionError:
        print("Error: Could not connect to server.")
        print("Please start the server first with: yamale-forms")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nDemo interrupted.")
        sys.exit(0)
