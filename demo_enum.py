#!/usr/bin/env python
"""
Demo script showing enum dropdown functionality.

This demonstrates:
1. Parsing schemas with enum validators
2. Validating data with enum fields
3. Both string and numeric enums
"""
import json
import requests
import sys


def demo_enum():
    """Run a demonstration of enum dropdown functionality."""
    base_url = "http://127.0.0.1:5000"
    
    print("=" * 70)
    print("Yamale Forms - Enum Dropdown Demo")
    print("=" * 70)
    print()
    
    # Example schema with enums
    schema = """# String enum for status
status: enum('pending', 'approved', 'rejected', 'on-hold')

# Numeric enum for priority
priority: enum(1, 2, 3, 4, 5)

# Optional enum for category
category: enum('work', 'personal', 'urgent', required=False)

# Mixed with other field types
name: str()
active: bool()"""
    
    print("1. Example Schema with Enum Validators:")
    print("-" * 70)
    print(schema)
    print()
    
    # Parse schema
    print("2. Parsing Schema and Extracting Enum Options...")
    print("-" * 70)
    response = requests.post(
        f"{base_url}/parse-schema",
        json={"schema": schema}
    )
    
    if response.status_code == 200:
        fields = response.json()['fields']
        print(f"✓ Found {len(fields)} fields:\n")
        for field in fields:
            required = "required" if field['required'] else "optional"
            if field['type'] == 'select':
                print(f"  • {field['name']} ({required})")
                print(f"    Type: DROPDOWN")
                print(f"    Options: {', '.join(field['options'])}")
            else:
                print(f"  • {field['name']}: {field['type']} ({required})")
    else:
        print(f"✗ Error: {response.json()}")
        return
    
    print()
    
    # Example valid data with enum values
    data = {
        "status": "approved",
        "priority": 3,
        "category": "work",
        "name": "John Doe",
        "active": True
    }
    
    print("3. Example Data with Enum Selections:")
    print("-" * 70)
    print(json.dumps(data, indent=2))
    print()
    
    # Validate data
    print("4. Validating Data Against Schema...")
    print("-" * 70)
    response = requests.post(
        f"{base_url}/validate",
        json={"schema": schema, "data": data}
    )
    
    if response.status_code == 200:
        result = response.json()
        if result['valid']:
            print("✓ Data is valid!")
            print("\n📋 Generated Python Dictionary:")
            print(json.dumps(result['data'], indent=2))
        else:
            print(f"✗ Validation failed: {result['error']}")
    else:
        print(f"✗ Error: {response.json()}")
    
    print()
    
    # Example with invalid enum value
    invalid_data = {
        "status": "invalid_status",  # Not in enum options
        "priority": 3,
        "name": "Jane Smith",
        "active": False
    }
    
    print("5. Testing with Invalid Enum Value:")
    print("-" * 70)
    print(f"Status: '{invalid_data['status']}' (not in allowed options)")
    print()
    
    print("6. Validation Result...")
    print("-" * 70)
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
    print("=" * 70)
    print("Demo Complete!")
    print("=" * 70)
    print()
    print("💡 To see the dropdown UI:")
    print("   1. Open http://127.0.0.1:5000 in your browser")
    print("   2. Paste the schema from above")
    print("   3. Click 'Load Schema'")
    print("   4. See the dropdowns for status, priority, and category fields!")
    print()


if __name__ == "__main__":
    try:
        demo_enum()
    except requests.exceptions.ConnectionError:
        print("Error: Could not connect to server.")
        print("Please start the server first with: yamale-forms")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nDemo interrupted.")
        sys.exit(0)
