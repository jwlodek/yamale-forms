# Yamale Forms

A Python web application that generates dynamic web forms from [Yamale](https://github.com/23andMe/Yamale) schemas and outputs valid Python dictionaries that pass schema validation.

## Features

- 🎨 **Dynamic Form Generation** - Automatically creates HTML forms from Yamale schemas
- ✅ **Real-time Validation** - Validates form data against your schema before submission
- 🎯 **Type Support** - Handles strings, integers, numbers, booleans, emails, and lists
- 🌐 **Web Interface** - Beautiful, responsive web UI
- 📦 **Easy to Use** - Simple CLI to start the server

## Installation

```bash
# Install in development mode
pip install -e .

# Or install dependencies manually
pip install yamale flask pyyaml
```

## Quick Start

### Start the server:

```bash
# Using the CLI command
yamale-forms

# Or run directly
python -m yamale_forms.cli

# Custom host and port
yamale-forms --host 0.0.0.0 --port 8080
```

### Using as a Python module:

```python
from yamale_forms import run_server

# Start the server programmatically
run_server(host='127.0.0.1', port=5000, debug=True)
```

## How It Works

1. **Enter Your Schema**: Paste your Yamale schema in YAML format
2. **Load Schema**: The app parses the schema and generates a form
3. **Fill Out Form**: Enter your data in the generated form fields
4. **Generate Dictionary**: Click submit to get a validated Python dictionary

## Example Schema

```yaml
name: str()
age: int()
email: email()
active: bool(required=False)
hobbies: list(str())
score: num()
```

This generates a form with:
- Text input for `name`
- Number input for `age`
- Email input for `email`
- Checkbox for `active` (optional)
- Text input for `hobbies` (comma-separated list)
- Number input for `score` (decimal allowed)

## Supported Yamale Types

- `str()` - Text input
- `int()` - Integer number input
- `num()` - Decimal number input
- `bool()` - Checkbox
- `enum('opt1', 'opt2', ...)` - Dropdown select menu with predefined options
- `list(type)` - Comma-separated values

All types support the `required=False` parameter for optional fields.

### Enum Validator

The `enum()` validator creates a dropdown menu in the UI with predefined options:

```yaml
# String enum
status: enum('pending', 'approved', 'rejected')

# Numeric enum
priority: enum(1, 2, 3, 4, 5)

# Optional enum
category: enum('work', 'personal', 'urgent', required=False)
```

The generated form will display a dropdown (select) element with the specified options.

## API Endpoints

- `GET /` - Main form interface
- `POST /parse-schema` - Parse a Yamale schema and return field metadata
- `POST /validate` - Validate data against a schema

## Development

```bash
# Install with dev dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Run in production mode
yamale-forms --no-debug
```

## Example Output

When you submit a form, you'll get a JSON-formatted Python dictionary:

```json
{
  "name": "John Doe",
  "age": 30,
  "email": "john@example.com",
  "active": true,
  "hobbies": ["reading", "coding", "hiking"],
  "score": 95.5
}
```

## License

MIT
