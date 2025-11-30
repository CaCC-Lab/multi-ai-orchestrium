"""
Example usage of the Simple HTTP Client
"""
from simple_http_client import SimpleHTTPClient


def main():
    # Create a client instance
    client = SimpleHTTPClient()
    
    print("Simple HTTP Client Example")
    print("=" * 30)
    
    # Example GET request
    print("\n1. Making a GET request:")
    try:
        response = client.get('https://httpbin.org/get')
        print(f"Status: {response.status}")
        print(f"Content type: {response.headers.get('Content-Type')}")
        print(f"Content preview: {response.content[:100]}...")
    except Exception as e:
        print(f"Error: {e}")
    
    # Example POST request with form data
    print("\n2. Making a POST request with form data:")
    try:
        response = client.post('https://httpbin.org/post', data={'key1': 'value1', 'key2': 'value2'})
        print(f"Status: {response.status}")
        print(f"Response: {response.content[:100]}...")
    except Exception as e:
        print(f"Error: {e}")
    
    # Example POST request with JSON data
    print("\n3. Making a POST request with JSON data:")
    try:
        response = client.post('https://httpbin.org/post', json_data={'name': 'John', 'age': 30})
        print(f"Status: {response.status}")
        print(f"Response: {response.content[:100]}...")
    except Exception as e:
        print(f"Error: {e}")
    
    # Example with custom headers
    print("\n4. Making a GET request with custom headers:")
    try:
        headers = {'User-Agent': 'SimpleHTTPClient/1.0', 'Authorization': 'Bearer token123'}
        response = client.get('https://httpbin.org/headers', headers=headers)
        print(f"Status: {response.status}")
        print(f"Response: {response.content[:100]}...")
    except Exception as e:
        print(f"Error: {e}")
    
    # Example using base URL
    print("\n5. Using base URL functionality:")
    try:
        api_client = SimpleHTTPClient(base_url='https://httpbin.org')
        response = api_client.get('/get')
        print(f"Status: {response.status}")
        print(f"Response: {response.content[:100]}...")
    except Exception as e:
        print(f"Error: {e}")


if __name__ == '__main__':
    main()