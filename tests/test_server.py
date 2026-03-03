"""Tests for the yamale-forms server."""
import pytest
from yamale_forms import create_app


@pytest.fixture
def client():
    """Create a test client for the Flask app."""
    app = create_app()
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client


def test_index_page(client):
    """Test that the index page loads."""
    response = client.get('/')
    assert response.status_code == 200
    assert b'Yamale Form Generator' in response.data


def test_parse_schema(client):
    """Test schema parsing endpoint."""
    schema = """name: str()
age: int()
email: str()"""
    
    response = client.post('/parse-schema',
                          json={'schema': schema},
                          content_type='application/json')
    
    assert response.status_code == 200
    data = response.get_json()
    assert 'fields' in data
    assert len(data['fields']) == 3
    
    # Check field names
    field_names = [f['name'] for f in data['fields']]
    assert 'name' in field_names
    assert 'age' in field_names
    assert 'email' in field_names


def test_validate_valid_data(client):
    """Test validation with valid data."""
    schema = """name: str()
age: int()"""
    
    data = {
        'name': 'John Doe',
        'age': 30
    }
    
    response = client.post('/validate',
                          json={'schema': schema, 'data': data},
                          content_type='application/json')
    
    assert response.status_code == 200
    result = response.get_json()
    assert result['valid'] is True
    assert result['data'] == data


def test_validate_invalid_data(client):
    """Test validation with invalid data."""
    schema = """name: str()
age: int()"""
    
    data = {
        'name': 'John Doe',
        'age': 'not a number'  # Invalid type
    }
    
    response = client.post('/validate',
                          json={'schema': schema, 'data': data},
                          content_type='application/json')
    
    assert response.status_code == 400
    result = response.get_json()
    assert result['valid'] is False
    assert 'error' in result


def test_parse_invalid_schema(client):
    """Test parsing an invalid schema."""
    schema = "invalid: yaml: syntax: ["
    
    response = client.post('/parse-schema',
                          json={'schema': schema},
                          content_type='application/json')
    
    assert response.status_code == 400
    data = response.get_json()
    assert 'error' in data


def test_parse_enum_schema(client):
    """Test parsing a schema with enum validators."""
    schema = """status: enum('pending', 'approved', 'rejected')
priority: enum(1, 2, 3)"""
    
    response = client.post('/parse-schema',
                          json={'schema': schema},
                          content_type='application/json')
    
    assert response.status_code == 200
    data = response.get_json()
    assert 'fields' in data
    assert len(data['fields']) == 2
    
    # Check status field
    status_field = next(f for f in data['fields'] if f['name'] == 'status')
    assert status_field['type'] == 'select'
    assert 'options' in status_field
    assert 'pending' in status_field['options']
    assert 'approved' in status_field['options']
    assert 'rejected' in status_field['options']
    
    # Check priority field
    priority_field = next(f for f in data['fields'] if f['name'] == 'priority')
    assert priority_field['type'] == 'select'
    assert 'options' in priority_field
    assert '1' in priority_field['options']
    assert '2' in priority_field['options']
    assert '3' in priority_field['options']


def test_validate_enum_data(client):
    """Test validation with enum fields."""
    schema = """status: enum('active', 'inactive')
priority: enum(1, 2, 3)"""
    
    data = {
        'status': 'active',
        'priority': 2
    }
    
    response = client.post('/validate',
                          json={'schema': schema, 'data': data},
                          content_type='application/json')
    
    assert response.status_code == 200
    result = response.get_json()
    assert result['valid'] is True

