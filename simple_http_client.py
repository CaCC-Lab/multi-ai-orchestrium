"""
Simple HTTP Client Implementation

This module provides a basic HTTP client with support for common HTTP methods.
"""

import urllib.request
import urllib.parse
import urllib.error
import json
from typing import Optional, Dict, Any, Union


class SimpleHTTPClient:
    """
    A simple HTTP client implementation using urllib.
    """
    
    def __init__(self, base_url: Optional[str] = None, headers: Optional[Dict[str, str]] = None):
        """
        Initialize the HTTP client.
        
        Args:
            base_url: Optional base URL to prepend to all requests
            headers: Optional default headers to include in all requests
        """
        self.base_url = base_url.rstrip('/') if base_url else ''
        self.default_headers = headers or {}
    
    def get(self, url: str, headers: Optional[Dict[str, str]] = None, timeout: int = 30) -> Dict[str, Any]:
        """
        Make a GET request.
        
        Args:
            url: The URL to send the GET request to
            headers: Optional headers to include in the request
            timeout: Request timeout in seconds
            
        Returns:
            Response data as a dictionary
        """
        full_url = self.base_url + url if self.base_url else url
        return self._make_request('GET', full_url, headers=headers, timeout=timeout)
    
    def post(self, url: str, data: Optional[Union[Dict, str]] = None, headers: Optional[Dict[str, str]] = None, timeout: int = 30) -> Dict[str, Any]:
        """
        Make a POST request.
        
        Args:
            url: The URL to send the POST request to
            data: The data to include in the request body
            headers: Optional headers to include in the request
            timeout: Request timeout in seconds
            
        Returns:
            Response data as a dictionary
        """
        full_url = self.base_url + url if self.base_url else url
        return self._make_request('POST', full_url, data=data, headers=headers, timeout=timeout)
    
    def put(self, url: str, data: Optional[Union[Dict, str]] = None, headers: Optional[Dict[str, str]] = None, timeout: int = 30) -> Dict[str, Any]:
        """
        Make a PUT request.
        
        Args:
            url: The URL to send the PUT request to
            data: The data to include in the request body
            headers: Optional headers to include in the request
            timeout: Request timeout in seconds
            
        Returns:
            Response data as a dictionary
        """
        full_url = self.base_url + url if self.base_url else url
        return self._make_request('PUT', full_url, data=data, headers=headers, timeout=timeout)
    
    def delete(self, url: str, headers: Optional[Dict[str, str]] = None, timeout: int = 30) -> Dict[str, Any]:
        """
        Make a DELETE request.
        
        Args:
            url: The URL to send the DELETE request to
            headers: Optional headers to include in the request
            timeout: Request timeout in seconds
            
        Returns:
            Response data as a dictionary
        """
        full_url = self.base_url + url if self.base_url else url
        return self._make_request('DELETE', full_url, headers=headers, timeout=timeout)
    
    def _make_request(self, method: str, url: str, data: Optional[Union[Dict, str]] = None, headers: Optional[Dict[str, str]] = None, timeout: int = 30) -> Dict[str, Any]:
        """
        Make an HTTP request.
        
        Args:
            method: HTTP method (GET, POST, PUT, DELETE)
            url: The URL to send the request to
            data: Optional data to include in the request body
            headers: Optional headers to include in the request
            timeout: Request timeout in seconds
            
        Returns:
            Response data as a dictionary
        """
        # Merge default headers with request headers
        req_headers = {**self.default_headers}
        if headers:
            req_headers.update(headers)
        
        # Prepare request data
        request_data = None
        if data:
            if isinstance(data, dict):
                # If Content-Type is not set, default to application/json
                if 'Content-Type' not in req_headers:
                    req_headers['Content-Type'] = 'application/json'
                    request_data = json.dumps(data).encode('utf-8')
                else:
                    # If content type is form, encode as form data
                    if req_headers['Content-Type'] == 'application/x-www-form-urlencoded':
                        request_data = urllib.parse.urlencode(data).encode('utf-8')
                    else:
                        request_data = json.dumps(data).encode('utf-8')
            else:
                request_data = data.encode('utf-8') if isinstance(data, str) else data
        
        # Create request object
        req = urllib.request.Request(url, data=request_data, headers=req_headers, method=method)
        
        try:
            with urllib.request.urlopen(req, timeout=timeout) as response:
                response_data = response.read().decode('utf-8')
                
                # Try to parse as JSON, fallback to raw text if not valid JSON
                try:
                    return {
                        'status_code': response.getcode(),
                        'headers': dict(response.headers),
                        'data': json.loads(response_data),
                        'raw_data': response_data
                    }
                except json.JSONDecodeError:
                    return {
                        'status_code': response.getcode(),
                        'headers': dict(response.headers),
                        'data': response_data,
                        'raw_data': response_data
                    }
        except urllib.error.HTTPError as e:
            # Handle HTTP errors (4xx, 5xx)
            error_data = e.read().decode('utf-8')
            try:
                error_json = json.loads(error_data)
            except json.JSONDecodeError:
                error_json = error_data
            
            return {
                'status_code': e.code,
                'headers': dict(e.headers),
                'error': True,
                'message': str(e),
                'data': error_json,
                'raw_data': error_data
            }
        except urllib.error.URLError as e:
            # Handle URL errors (network issues, etc.)
            return {
                'status_code': None,
                'error': True,
                'message': str(e),
                'data': None
            }
        except Exception as e:
            # Handle other errors
            return {
                'status_code': None,
                'error': True,
                'message': str(e),
                'data': None
            }


# Example usage
if __name__ == "__main__":
    # Create a client instance
    client = SimpleHTTPClient()
    
    # Example GET request
    print("Making a GET request to httpbin.org...")
    response = client.get("https://httpbin.org/get")
    print(f"Status: {response['status_code']}")
    print(f"Data: {response['data']}")
    
    # Example POST request
    print("\nMaking a POST request to httpbin.org...")
    post_data = {"key": "value", "name": "Simple HTTP Client"}
    response = client.post("https://httpbin.org/post", data=post_data)
    print(f"Status: {response['status_code']}")
    print(f"Data: {response['data']}")
    
    # Example with custom headers
    print("\nMaking a GET request with custom headers...")
    headers = {"User-Agent": "SimpleHTTPClient/1.0"}
    response = client.get("https://httpbin.org/headers", headers=headers)
    print(f"Status: {response['status_code']}")
    print(f"Data: {response['data']}")