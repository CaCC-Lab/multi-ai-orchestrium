"""
Simple HTTP Client Implementation
Provides basic HTTP request functionality using urllib
"""

import urllib.request
import urllib.parse
import urllib.error
import json


class SimpleHTTPClient:
    """
    A simple HTTP client implementation for making GET and POST requests
    """
    
    def __init__(self, base_url=None):
        """
        Initialize the HTTP client
        
        :param base_url: Optional base URL to prepend to all requests
        """
        self.base_url = base_url.rstrip('/') if base_url else ''
    
    def get(self, url, headers=None):
        """
        Perform a GET request
        
        :param url: URL to send the GET request to
        :param headers: Optional dictionary of headers to include
        :return: Response object with status, headers, and content
        """
        full_url = self._build_url(url)
        return self._request('GET', full_url, headers=headers)
    
    def post(self, url, data=None, headers=None, json_data=None):
        """
        Perform a POST request
        
        :param url: URL to send the POST request to
        :param data: Optional form data to send (dict or bytes)
        :param headers: Optional dictionary of headers to include
        :param json_data: Optional JSON data to send (will be serialized and appropriate Content-Type header added)
        :return: Response object with status, headers, and content
        """
        full_url = self._build_url(url)
        
        # Handle JSON data
        if json_data is not None:
            if headers is None:
                headers = {}
            headers['Content-Type'] = 'application/json'
            data = json.dumps(json_data).encode('utf-8')
        
        return self._request('POST', full_url, data=data, headers=headers)
    
    def put(self, url, data=None, headers=None, json_data=None):
        """
        Perform a PUT request
        
        :param url: URL to send the PUT request to
        :param data: Optional form data to send (dict or bytes)
        :param headers: Optional dictionary of headers to include
        :param json_data: Optional JSON data to send (will be serialized and appropriate Content-Type header added)
        :return: Response object with status, headers, and content
        """
        full_url = self._build_url(url)
        
        # Handle JSON data
        if json_data is not None:
            if headers is None:
                headers = {}
            headers['Content-Type'] = 'application/json'
            data = json.dumps(json_data).encode('utf-8')
        
        return self._request('PUT', full_url, data=data, headers=headers)
    
    def delete(self, url, headers=None):
        """
        Perform a DELETE request
        
        :param url: URL to send the DELETE request to
        :param headers: Optional dictionary of headers to include
        :return: Response object with status, headers, and content
        """
        full_url = self._build_url(url)
        return self._request('DELETE', full_url, headers=headers)
    
    def _build_url(self, url):
        """Build the full URL by combining base URL if set"""
        if self.base_url and not url.startswith(('http://', 'https://')):
            return f"{self.base_url}/{url.lstrip('/')}"
        return url
    
    def _request(self, method, url, data=None, headers=None):
        """
        Internal method to make the actual HTTP request
        
        :param method: HTTP method (GET, POST, etc.)
        :param url: Full URL to request
        :param data: Request body data (for POST/PUT)
        :param headers: Dictionary of headers to include
        :return: Response object
        """
        if headers is None:
            headers = {}
        
        # Create request object
        req = urllib.request.Request(url, method=method, headers=headers)
        
        # Add data for methods that support it
        if data is not None and isinstance(data, dict):
            data = urllib.parse.urlencode(data).encode('utf-8')
        elif isinstance(data, str):
            data = data.encode('utf-8')
        
        if data is not None:
            req.data = data
        
        try:
            # Make the request
            response = urllib.request.urlopen(req)
            content = response.read()
            
            # Try to decode content as string
            try:
                content = content.decode('utf-8')
            except UnicodeDecodeError:
                # If UTF-8 fails, return as bytes
                pass
            
            return HTTPResponse(
                status=response.getcode(),
                headers=dict(response.headers),
                content=content,
                raw_content=content if isinstance(content, bytes) else content.encode('utf-8')
            )
        except urllib.error.HTTPError as e:
            # Handle HTTP errors (4xx, 5xx)
            content = e.read().decode('utf-8')
            return HTTPResponse(
                status=e.getcode(),
                headers=dict(e.headers),
                content=content,
                raw_content=content.encode('utf-8')
            )
        except urllib.error.URLError as e:
            # Handle URL/Network errors
            raise HTTPClientError(f"Network error: {str(e)}")
        except Exception as e:
            # Handle any other errors
            raise HTTPClientError(f"Request failed: {str(e)}")


class HTTPResponse:
    """
    Represents an HTTP response
    """
    def __init__(self, status, headers, content, raw_content):
        self.status = status
        self.headers = headers
        self.content = content
        self.raw_content = raw_content
    
    def json(self):
        """
        Parse the response content as JSON
        
        :return: Parsed JSON data
        """
        if isinstance(self.content, bytes):
            content = self.content.decode('utf-8')
        else:
            content = self.content
        return json.loads(content)
    
    def __repr__(self):
        return f"HTTPResponse(status={self.status}, headers={self.headers}, content_length={len(self.content) if self.content else 0})"


class HTTPClientError(Exception):
    """
    Custom exception for HTTP client errors
    """
    pass