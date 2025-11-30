import json
import threading
import time
from simple_http_client import SimpleHTTPClient
import test_server


def run_local_server():
    """Run the test server in a separate thread."""
    server_address = ('localhost', 8000)
    httpd = test_server.HTTPServer(server_address, test_server.TestHTTPRequestHandler)
    print(f"Starting test server on {server_address[0]}:{server_address[1]}")
    httpd.serve_forever()


def test_with_local_server():
    """Test the HTTP client with the local server."""
    print("\n=== Testing with Local Server ===\n")
    
    # Start the test server in a separate thread
    server_thread = threading.Thread(target=run_local_server, daemon=True)
    server_thread.start()
    
    # Give the server a moment to start
    time.sleep(1)
    
    # Create a client for the local server
    client = SimpleHTTPClient(base_url="http://localhost:8000")
    
    print("1. Testing GET request to local server:")
    try:
        response = client.get("/get")
        print(f"   Status: {response['status_code']}")
        print(f"   Method: {response['body'].get('method')}")
        print(f"   Path: {response['body'].get('path')}")
    except Exception as e:
        print(f"   Error: {e}")
    
    print("\n2. Testing POST request with JSON data:")
    try:
        data = {"name": "Test User", "id": 123}
        response = client.post("/post", data=data)
        print(f"   Status: {response['status_code']}")
        print(f"   Received data: {response['body'].get('received_data')}")
    except Exception as e:
        print(f"   Error: {e}")
    
    print("\n3. Testing 404 error handling:")
    try:
        response = client.get("/error404")
        print(f"   Status: {response['status_code']}")
        print(f"   Error flag: {response.get('error', False)}")
        print(f"   Error message: {response['body'].get('error')}")
    except Exception as e:
        print(f"   Error: {e}")
    
    print("\n4. Testing 500 error handling:")
    try:
        response = client.get("/error500")
        print(f"   Status: {response['status_code']}")
        print(f"   Error flag: {response.get('error', False)}")
        print(f"   Error message: {response['body'].get('error')}")
    except Exception as e:
        print(f"   Error: {e}")
    
    print("\n5. Testing client with default headers:")
    try:
        client_with_headers = SimpleHTTPClient(
            base_url="http://localhost:8000",
            headers={"X-Custom-Header": "test-value", "User-Agent": "SimpleHTTPClient/1.0"}
        )
        response = client_with_headers.get("/get")
        print(f"   Status: {response['status_code']}")
        received_headers = response['body'].get('headers', {})
        print(f"   Custom header sent: {'X-Custom-Header' in received_headers}")
        print(f"   User-Agent sent: {'User-Agent' in received_headers}")
    except Exception as e:
        print(f"   Error: {e}")
    
    print("\n6. Testing POST with custom headers:")
    try:
        data = {"test": "data"}
        headers = {"Authorization": "Bearer test-token", "X-Test": "value"}
        response = client.post("/post", data=data, headers=headers)
        print(f"   Status: {response['status_code']}")
        received_headers = response['body'].get('headers', {})
        print(f"   Authorization header sent: {'Authorization' in received_headers}")
        print(f"   X-Test header sent: {'X-Test' in received_headers}")
    except Exception as e:
        print(f"   Error: {e}")

    print("\n=== Local server tests completed ===")


def main():
    """Run all tests."""
    print("=== Simple HTTP Client Prototype ===\n")
    
    # Run tests with external services
    client = SimpleHTTPClient(base_url="https://jsonplaceholder.typicode.com")
    
    print("1. Testing GET request with JSONPlaceholder:")
    try:
        response = client.get("/posts/1")
        print(f"   Status: {response['status_code']}")
        if response['status_code'] == 200:
            print(f"   Title: {response['body'].get('title', 'N/A')[:50]}...")
    except Exception as e:
        print(f"   Error: {e}")
    
    print("\n2. Testing POST request with JSONPlaceholder:")
    try:
        data = {
            "title": "Test Post",
            "body": "This is a test post body",
            "userId": 1
        }
        response = client.post("/posts", data=data)
        print(f"   Status: {response['status_code']}")
        if response['status_code'] in [200, 201]:
            print(f"   Created post ID: {response['body'].get('id')}")
    except Exception as e:
        print(f"   Error: {e}")
    
    # For the local server test, comment it out to avoid blocking
    # test_with_local_server()


if __name__ == "__main__":
    main()