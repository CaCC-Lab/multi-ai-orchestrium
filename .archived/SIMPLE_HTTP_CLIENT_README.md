# Simple HTTP Client

A lightweight, easy-to-use HTTP client implementation in Python using urllib.

## Features

- Supports GET, POST, PUT, DELETE methods
- Custom headers support
- JSON data handling
- Base URL configuration
- Comprehensive error handling
- Response parsing utilities
- Unit tests included

## Installation

No external dependencies required - uses Python's built-in urllib library.

## Usage

### Basic Usage

```python
from simple_http_client import SimpleHTTPClient

# Create client instance
client = SimpleHTTPClient()

# Make a GET request
response = client.get('https://httpbin.org/get')
print(response.status)  # HTTP status code
print(response.content)  # Response content
print(response.headers)  # Response headers

# Make a POST request with form data
response = client.post('https://httpbin.org/post', data={'key': 'value'})

# Make a POST request with JSON data
response = client.post('https://httpbin.org/post', json_data={'name': 'John', 'age': 30})

# Make a request with custom headers
headers = {'Authorization': 'Bearer token123', 'User-Agent': 'MyApp/1.0'}
response = client.get('https://httpbin.org/headers', headers=headers)
```

### Using Base URL

```python
# Create a client with a base URL
api_client = SimpleHTTPClient(base_url='https://api.example.com')

# Requests will be made to https://api.example.com/endpoint
response = api_client.get('/endpoint')
```

### Response Handling

```python
response = client.get('https://httpbin.org/json')

# Access response properties
print(response.status)  # Status code
print(response.headers)  # Headers dict
print(response.content)  # Raw content

# Parse JSON response
try:
    json_data = response.json()
    print(json_data)
except ValueError:
    print("Response was not valid JSON")
```

## API

### SimpleHTTPClient

- `__init__(base_url=None)` - Initialize client with optional base URL
- `get(url, headers=None)` - Make GET request
- `post(url, data=None, headers=None, json_data=None)` - Make POST request
- `put(url, data=None, headers=None, json_data=None)` - Make PUT request
- `delete(url, headers=None)` - Make DELETE request

### HTTPResponse

- `status` - HTTP status code
- `headers` - Dictionary of response headers
- `content` - Response content as string or bytes
- `json()` - Parse content as JSON

## Error Handling

The client handles various errors:

- `HTTPClientError` - General client errors
- HTTP error responses (4xx, 5xx) are returned as responses with error status codes
- Network errors are caught and re-raised as HTTPClientError

## Testing

Run the tests:

```bash
python -m pytest test_simple_http_client.py
```

Or:

```bash
python -m unittest test_simple_http_client.py
```

## Example

Check `example_usage.py` for a complete example showing various usage patterns.