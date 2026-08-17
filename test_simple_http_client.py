"""
Test suite for the simple HTTP client implementation.
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from simple_http_client import SimpleHTTPClient


def test_get_request():
    """Test GET request functionality."""
    print("Testing GET request...")
    client = SimpleHTTPClient()
    response = client.get("https://httpbin.org/get")
    
    assert response['status_code'] == 200
    assert 'headers' in response
    assert 'data' in response
    print("✓ GET request test passed")


def test_post_request():
    """Test POST request functionality."""
    print("Testing POST request...")
    client = SimpleHTTPClient()
    post_data = {"key": "test_value", "test": "simple_http_client"}
    response = client.post("https://httpbin.org/post", data=post_data)
    
    assert response['status_code'] == 200
    assert 'headers' in response
    assert 'data' in response
    assert response['data']['json']['key'] == 'test_value'
    print("✓ POST request test passed")


def test_put_request():
    """Test PUT request functionality."""
    print("Testing PUT request...")
    client = SimpleHTTPClient()
    put_data = {"updated": "data", "id": 123}
    response = client.put("https://httpbin.org/put", data=put_data)
    
    assert response['status_code'] == 200
    assert 'headers' in response
    assert 'data' in response
    print("✓ PUT request test passed")


def test_delete_request():
    """Test DELETE request functionality."""
    print("Testing DELETE request...")
    client = SimpleHTTPClient()
    response = client.delete("https://httpbin.org/delete")
    
    assert response['status_code'] == 200
    assert 'headers' in response
    assert 'data' in response
    print("✓ DELETE request test passed")


def test_custom_headers():
    """Test custom headers functionality."""
    print("Testing custom headers...")
    client = SimpleHTTPClient()
    headers = {"User-Agent": "SimpleHTTPClient/1.0", "X-Test": "value"}
    response = client.get("https://httpbin.org/headers", headers=headers)
    
    assert response['status_code'] == 200
    assert response['data']['headers']['User-Agent'] == "SimpleHTTPClient/1.0"
    assert response['data']['headers']['X-Test'] == "value"
    print("✓ Custom headers test passed")


def test_base_url():
    """Test base URL functionality."""
    print("Testing base URL...")
    client = SimpleHTTPClient(base_url="https://httpbin.org")
    response = client.get("/get")
    
    assert response['status_code'] == 200
    print("✓ Base URL test passed")


def test_error_handling():
    """Test error handling for invalid URLs."""
    print("Testing error handling...")
    client = SimpleHTTPClient()
    
    # This should not crash, but return an error response
    response = client.get("https://invalid-url-that-does-not-exist-12345.com")
    assert response['error'] is True
    print("✓ Error handling test passed")


def run_all_tests():
    """Run all tests."""
    print("Starting HTTP client tests...\n")
    
    try:
        test_get_request()
        test_post_request()
        test_put_request()
        test_delete_request()
        test_custom_headers()
        test_base_url()
        test_error_handling()
        
        print("\n✓ All tests passed successfully!")
    except Exception as e:
        print(f"\n✗ Test failed with error: {e}")
        return False
    
    return True


if __name__ == "__main__":
    success = run_all_tests()
    if not success:
        sys.exit(1)