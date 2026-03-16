"""Flask server that generates forms from yamale schemas."""
import json
from flask import Flask, render_template_string, request, jsonify
import yamale
import yamale.validators


def parse_schema_field(field_name, field_type: yamale.validators.Validator):
    """Parse a yamale schema field and return form field metadata."""
    field_info = {
        'name': field_name,
        'type': 'text',
        'required': field_type.is_required,
        'is_list': False,
    }
    
    # Check if it's an Enum validator (has enums attribute)
    if isinstance(field_type, yamale.validators.Enum):
        field_info['type'] = 'select'
        # Extract enum values directly from the validator
        field_info['options'] = [str(val) for val in field_type.enums]
        # Check if field is required
        field_info['required'] = field_type.is_required
        return field_info
    
    # Convert field_type to string for parsing
    type_str = str(field_type)
    
    # Check if it's a list
    if 'list(' in type_str.lower():
        field_info['is_list'] = True
        # Extract inner type
        start = type_str.find('(')
        end = type_str.rfind(')')
        if start != -1 and end != -1:
            inner_type = type_str[start+1:end].strip()
            type_str = inner_type
    
    # Check if field is required (doesn't have required=False)
    if 'required=False' in type_str:
        field_info['required'] = False
    
    # Determine HTML input type based on yamale type
    type_lower = type_str.lower()
    
    if 'str(' in type_lower or 'string' in type_lower:
        field_info['type'] = 'text'
    elif 'int(' in type_lower or 'integer' in type_lower:
        field_info['type'] = 'number'
        field_info['step'] = '1'
    elif 'num(' in type_lower or 'number' in type_lower:
        field_info['type'] = 'number'
        field_info['step'] = 'any'
    elif 'bool(' in type_lower or 'boolean' in type_lower:
        field_info['type'] = 'checkbox'
    elif 'email' in type_lower:
        field_info['type'] = 'email'
    
    return field_info


def extract_schema_fields(schema_dict):
    """Extract fields from a yamale schema dictionary."""
    fields = []
    for field_name, field_type in schema_dict.items():
        field_info = parse_schema_field(field_name, field_type)
        fields.append(field_info)
    return fields


HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Yamale Form Generator</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        .container {
            max-width: 800px;
            margin: 0 auto;
        }
        .card {
            background: white;
            border-radius: 12px;
            box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
            padding: 40px;
            margin-bottom: 20px;
        }
        h1 {
            color: #333;
            margin-bottom: 10px;
            font-size: 2em;
        }
        .subtitle {
            color: #666;
            margin-bottom: 30px;
            font-size: 1.1em;
        }
        .form-group {
            margin-bottom: 20px;
        }
        label {
            display: block;
            margin-bottom: 8px;
            color: #333;
            font-weight: 500;
            font-size: 0.95em;
        }
        .required {
            color: #e74c3c;
        }
        input[type="text"],
        input[type="number"],
        input[type="email"],
        select,
        textarea {
            width: 100%;
            padding: 12px;
            border: 2px solid #e0e0e0;
            border-radius: 6px;
            font-size: 1em;
            transition: border-color 0.3s;
        }
        input[type="text"]:focus,
        input[type="number"]:focus,
        input[type="email"]:focus,
        select:focus,
        textarea:focus {
            outline: none;
            border-color: #667eea;
        }
        select {
            cursor: pointer;
            background-color: white;
        }
        input[type="checkbox"] {
            width: 20px;
            height: 20px;
            cursor: pointer;
        }
        .checkbox-group {
            display: flex;
            align-items: center;
            gap: 10px;
        }
        .list-hint {
            font-size: 0.85em;
            color: #666;
            margin-top: 5px;
            font-style: italic;
        }
        .button-group {
            display: flex;
            gap: 10px;
            margin-top: 30px;
        }
        button {
            flex: 1;
            padding: 14px 28px;
            border: none;
            border-radius: 6px;
            font-size: 1em;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s;
        }
        .btn-primary {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
        }
        .btn-primary:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 20px rgba(102, 126, 234, 0.4);
        }
        .btn-secondary {
            background: #f0f0f0;
            color: #333;
        }
        .btn-secondary:hover {
            background: #e0e0e0;
        }
        .output {
            background: #f8f9fa;
            border: 2px solid #e0e0e0;
            border-radius: 6px;
            padding: 20px;
            margin-top: 20px;
            display: none;
        }
        .output.show {
            display: block;
        }
        .output h3 {
            color: #333;
            margin-bottom: 15px;
        }
        pre {
            background: #2d2d2d;
            color: #f8f8f2;
            padding: 15px;
            border-radius: 6px;
            overflow-x: auto;
            font-family: 'Monaco', 'Menlo', 'Ubuntu Mono', monospace;
            font-size: 0.9em;
            line-height: 1.5;
        }
        .error {
            background: #fee;
            border: 2px solid #fcc;
            color: #c33;
            padding: 15px;
            border-radius: 6px;
            margin-top: 20px;
        }
        .success {
            background: #efe;
            border: 2px solid #cfc;
            color: #3c3;
            padding: 15px;
            border-radius: 6px;
            margin-top: 20px;
        }
        .schema-upload {
            margin-bottom: 30px;
            padding: 20px;
            background: #f8f9fa;
            border-radius: 6px;
        }
        .schema-upload h2 {
            color: #333;
            margin-bottom: 15px;
            font-size: 1.3em;
        }
        textarea#schema-input {
            font-family: 'Monaco', 'Menlo', 'Ubuntu Mono', monospace;
            font-size: 0.9em;
            min-height: 150px;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="card">
            <h1>📝 Yamale Form Generator</h1>
            <p class="subtitle">Generate forms from Yamale schemas and create valid Python dictionaries</p>
            
            <div class="schema-upload">
                <h2>1. Enter Your Yamale Schema</h2>
                <div class="form-group">
                    <label for="schema-input">Schema (YAML format):</label>
                    <textarea id="schema-input" placeholder="name: str()
age: int()
email: email()
active: bool(required=False)">{{ default_schema }}</textarea>
                </div>
                <button class="btn-primary" onclick="loadSchema()">Load Schema</button>
            </div>
            
            <div id="form-section" style="display: none;">
                <h2>2. Fill Out the Form</h2>
                <form id="data-form">
                    <div id="form-fields"></div>
                    <div class="button-group">
                        <button type="submit" class="btn-primary">Generate Dictionary</button>
                        <button type="button" class="btn-secondary" onclick="resetForm()">Reset</button>
                    </div>
                </form>
            </div>
            
            <div id="output" class="output">
                <h3>Generated Python Dictionary:</h3>
                <pre id="output-content"></pre>
            </div>
            
            <div id="message"></div>
        </div>
    </div>
    
    <script>
        let currentSchema = null;
        
        async function loadSchema() {
            const schemaText = document.getElementById('schema-input').value;
            const messageDiv = document.getElementById('message');
            messageDiv.innerHTML = '';
            
            try {
                const response = await fetch('/parse-schema', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({ schema: schemaText }),
                });
                
                const data = await response.json();
                
                if (data.error) {
                    messageDiv.innerHTML = `<div class="error">${data.error}</div>`;
                    return;
                }
                
                currentSchema = data.fields;
                renderForm(data.fields);
                document.getElementById('form-section').style.display = 'block';
                messageDiv.innerHTML = '<div class="success">Schema loaded successfully! Fill out the form below.</div>';
                
            } catch (error) {
                messageDiv.innerHTML = `<div class="error">Error: ${error.message}</div>`;
            }
        }
        
        function renderForm(fields) {
            const formFields = document.getElementById('form-fields');
            formFields.innerHTML = '';
            
            fields.forEach(field => {
                const formGroup = document.createElement('div');
                formGroup.className = 'form-group';
                
                if (field.type === 'checkbox') {
                    formGroup.innerHTML = `
                        <div class="checkbox-group">
                            <input type="checkbox" id="${field.name}" name="${field.name}" 
                                   ${field.required ? 'required' : ''}>
                            <label for="${field.name}">
                                ${field.name} ${field.required ? '<span class="required">*</span>' : ''}
                            </label>
                        </div>
                    `;
                } else if (field.type === 'select') {
                    const options = field.options || [];
                    const optionsHtml = options.map(opt => 
                        `<option value="${opt}">${opt}</option>`
                    ).join('');
                    
                    formGroup.innerHTML = `
                        <label for="${field.name}">
                            ${field.name} ${field.required ? '<span class="required">*</span>' : ''}
                        </label>
                        <select id="${field.name}" name="${field.name}" 
                                ${field.required ? 'required' : ''}>
                            ${!field.required ? '<option value="">-- Select --</option>' : ''}
                            ${optionsHtml}
                        </select>
                    `;
                } else if (field.is_list) {
                    // Render dynamic list entry boxes with required/optional logic
                    let listEntriesHtml = '';
                    if (field.required) {
                        // Start with one entry, no remove button
                        listEntriesHtml = `<div class="list-entry">
                            <input type="${field.type}" name="${field.name}" required>
                            <button type="button" class="add-list-entry" title="Add"><span>＋</span></button>
                        </div>`;
                    } else {
                        // Start with no entries
                        listEntriesHtml = '';
                    }
                    formGroup.innerHTML = `
                        <label>${field.name} ${field.required ? '<span class="required">*</span>' : ''}</label>
                        <div class="list-inputs" id="${field.name}-list">
                            ${listEntriesHtml}
                        </div>
                        <div class="list-hint">Add or remove entries as needed</div>
                    `;
                } else {
                    const inputType = field.type;
                    const stepAttr = field.step ? `step="${field.step}"` : '';
                    formGroup.innerHTML = `
                        <label for="${field.name}">
                            ${field.name} ${field.required ? '<span class="required">*</span>' : ''}
                        </label>
                        <input type="${inputType}" id="${field.name}" name="${field.name}" 
                               ${field.required ? 'required' : ''} ${stepAttr}>
                    `;
                }
                
                formFields.appendChild(formGroup);
                // Add dynamic list entry logic
                if (field.is_list) {
                    const listDiv = formGroup.querySelector('.list-inputs');
                    listDiv.addEventListener('click', function(e) {
                        if (e.target.classList.contains('add-list-entry') || e.target.closest('.add-list-entry')) {
                            const entryDiv = document.createElement('div');
                            entryDiv.className = 'list-entry';
                            // For required lists, allow remove only if more than one entry
                            if (field.required) {
                                entryDiv.innerHTML = `<input type="${field.type}" name="${field.name}" required> <button type="button" class="remove-list-entry" title="Remove"><span>🗑️</span></button>`;
                            } else {
                                entryDiv.innerHTML = `<input type="${field.type}" name="${field.name}"> <button type="button" class="remove-list-entry" title="Remove"><span>🗑️</span></button>`;
                            }
                            listDiv.appendChild(entryDiv);
                            updateListEntryButtons();
                        } else if (e.target.classList.contains('remove-list-entry') || e.target.closest('.remove-list-entry')) {
                            const entry = e.target.closest('.list-entry');
                            if (entry) entry.remove();
                            updateListEntryButtons();
                        }
                    });
                    // For optional lists, allow user to add first entry
                    if (!field.required) {
                        const addBtn = document.createElement('button');
                        addBtn.type = 'button';
                        addBtn.className = 'add-list-entry';
                        addBtn.title = 'Add';
                        addBtn.innerHTML = '<span>＋</span>';
                        listDiv.appendChild(addBtn);
                    }
                    // Helper to update remove button visibility
                    function updateListEntryButtons() {
                        const entries = Array.from(listDiv.querySelectorAll('.list-entry'));
                        entries.forEach((entry, idx) => {
                            const removeBtn = entry.querySelector('.remove-list-entry');
                            if (field.required) {
                                // Only allow remove if more than one entry
                                if (removeBtn) removeBtn.style.display = entries.length > 1 ? '' : 'none';
                            } else {
                                // Always allow remove for optional lists
                                if (removeBtn) removeBtn.style.display = '';
                            }
                        });
                    }
                    updateListEntryButtons();
                }
            });
        }
        
        document.getElementById('data-form').addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const formData = new FormData(e.target);
            const data = {};
            
            currentSchema.forEach(field => {
                if (field.type === 'checkbox') {
                    data[field.name] = document.getElementById(field.name).checked;
                } else if (field.type === 'select') {
                    const value = formData.get(field.name);
                    if (value && !isNaN(value) && value.trim() !== '') {
                        data[field.name] = value.includes('.') ? parseFloat(value) : parseInt(value);
                    } else {
                        data[field.name] = value || (field.required ? '' : null);
                    }
                } else if (field.is_list) {
                    // Collect all list entry values
                    const entries = Array.from(document.querySelectorAll(`#${field.name}-list input[name='${field.name}']`));
                    data[field.name] = entries.map(entry => entry.value).filter(v => v !== '');
                } else if (field.type === 'number') {
                    const value = formData.get(field.name);
                    if (value) {
                        data[field.name] = field.step === '1' ? parseInt(value) : parseFloat(value);
                    } else if (!field.required) {
                        data[field.name] = null;
                    }
                } else {
                    const value = formData.get(field.name);
                    data[field.name] = value || (field.required ? '' : null);
                }
            });
            
            try {
                const response = await fetch('/validate', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        schema: document.getElementById('schema-input').value,
                        data: data
                    }),
                });
                
                const result = await response.json();
                const outputDiv = document.getElementById('output');
                const outputContent = document.getElementById('output-content');
                const messageDiv = document.getElementById('message');
                
                if (result.valid) {
                    outputContent.textContent = JSON.stringify(result.data, null, 2);
                    outputDiv.classList.add('show');
                    messageDiv.innerHTML = '<div class="success">✓ Data is valid and matches the schema!</div>';
                } else {
                    messageDiv.innerHTML = `<div class="error">Validation failed: ${result.error}</div>`;
                    outputDiv.classList.remove('show');
                }
                
            } catch (error) {
                document.getElementById('message').innerHTML = 
                    `<div class="error">Error: ${error.message}</div>`;
            }
        });
        
        function resetForm() {
            document.getElementById('data-form').reset();
            document.getElementById('output').classList.remove('show');
            document.getElementById('message').innerHTML = '';
        }
    </script>
</body>
</html>
"""


def create_app(schema_file=None):
    """Create and configure the Flask application."""
    app = Flask(__name__)
    
    default_schema = """name: str()
age: int()
email: str()
status: enum('active', 'inactive', 'pending')
active: bool(required=False)"""
    
    @app.route('/')
    def index():
        """Render the main form page."""
        return render_template_string(HTML_TEMPLATE, default_schema=default_schema)
    
    @app.route('/parse-schema', methods=['POST'])
    def parse_schema():
        """Parse a yamale schema and return field metadata."""
        try:
            data = request.json
            schema_text = data.get('schema', '')
            
            # Save schema to temporary file
            import tempfile
            import os
            
            with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
                f.write(schema_text)
                schema_path = f.name
            
            try:
                # Load the schema
                schema = yamale.make_schema(schema_path)
                
                # Extract fields from the schema
                schema_dict = schema.dict
                fields = extract_schema_fields(schema_dict)
                
                return jsonify({'fields': fields})
                
            finally:
                # Clean up temp file
                os.unlink(schema_path)
                
        except Exception as e:
            return jsonify({'error': str(e)}), 400
    
    @app.route('/validate', methods=['POST'])
    def validate():
        """Validate data against a yamale schema."""
        try:
            request_data = request.json
            schema_text = request_data.get('schema', '')
            data = request_data.get('data', {})
            
            # Save schema and data to temporary files
            import tempfile
            import os
            import yaml
            
            with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
                f.write(schema_text)
                schema_path = f.name
            
            with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
                yaml.dump(data, f)
                data_path = f.name
            
            try:
                # Load schema and data
                schema = yamale.make_schema(schema_path)
                data_to_validate = yamale.make_data(data_path)
                
                # Validate
                yamale.validate(schema, data_to_validate)
                
                return jsonify({
                    'valid': True,
                    'data': data
                })
                
            except yamale.YamaleError as e:
                return jsonify({
                    'valid': False,
                    'error': str(e)
                }), 400
                
            finally:
                # Clean up temp files
                os.unlink(schema_path)
                os.unlink(data_path)
                
        except Exception as e:
            return jsonify({
                'valid': False,
                'error': str(e)
            }), 400
    
    return app


def run_server(host='127.0.0.1', port=5000, debug=True):
    """Run the Flask development server."""
    app = create_app()
    print(f"\n🚀 Starting Yamale Forms server...")
    print(f"📝 Open your browser to: http://{host}:{port}")
    print(f"Press CTRL+C to stop the server\n")
    app.run(host=host, port=port, debug=debug)


if __name__ == '__main__':
    run_server()
