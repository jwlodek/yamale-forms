# Enum Dropdown Feature

## Overview
Added support for Yamale's `enum()` validator, which generates dropdown select menus in the web form UI.

## Implementation Details

### 1. Schema Parsing
- Detects `enum()` validators by checking for the `enums` attribute on yamale validator objects
- Extracts enum values directly from `validator.enums` tuple
- Automatically handles both string and numeric enum values
- Respects the `required=False` parameter

### 2. UI Rendering
- Enum fields are rendered as HTML `<select>` dropdowns
- Required fields start without a default selection
- Optional fields include a "-- Select --" placeholder option
- Styled consistently with other form inputs

### 3. Data Handling
- Form submission correctly captures selected dropdown values
- Automatically converts numeric strings to integers/floats when appropriate
- Validates selected values against the schema

## Example Schemas

### String Enum
```yaml
status: enum('pending', 'approved', 'rejected', 'on-hold')
```
Creates a dropdown with four text options.

### Numeric Enum
```yaml
priority: enum(1, 2, 3, 4, 5)
```
Creates a dropdown with five numeric options.

### Optional Enum
```yaml
category: enum('work', 'personal', 'urgent', required=False)
```
Creates an optional dropdown with a "-- Select --" placeholder.

## Testing

All tests pass, including:
- `test_parse_enum_schema` - Validates enum field parsing
- `test_validate_enum_data` - Confirms data validation works with enums

Run tests with:
```bash
pytest tests/test_server.py -v
```

## Files Modified

1. **server.py**
   - Updated `parse_schema_field()` to detect and extract enum values
   - Added CSS styling for `<select>` elements
   - Updated JavaScript `renderForm()` to render dropdowns
   - Updated form submission handler to process select values

2. **test_server.py**
   - Added `test_parse_enum_schema()` test
   - Added `test_validate_enum_data()` test

3. **README.md**
   - Documented enum validator support
   - Added examples of enum usage

## Usage

1. Start the server: `yamale-forms`
2. Open http://127.0.0.1:5000
3. Enter a schema with enum validators
4. Click "Load Schema"
5. See dropdown menus for enum fields!

The generated form will have beautiful, user-friendly dropdown menus for selecting from predefined options.
