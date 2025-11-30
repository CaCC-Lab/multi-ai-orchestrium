"""
Tests for the Simple HTTP Client
"""
import unittest
from unittest.mock import patch, Mock
import json
from simple_http_client import SimpleHTTPClient, HTTPResponse, HTTPClientError


class TestSimpleHTTPClient(unittest.TestCase):
    
    def setUp(self):
        self.client = SimpleHTTPClient()
    
    @patch('urllib.request.urlopen')
    def test_get_request_success(self, mock_urlopen):
        # Mock response
        mock_response = Mock()
        mock_response.getcode.return_value = 200
        mock_response.read.return_value = b'{"message": "success"}'
        mock_response.headers = {'Content-Type': 'application/json'}
        mock_urlopen.return_value = mock_response
        
        response = self.client.get('https://httpbin.org/get')
        
        self.assertEqual(response.status, 200)
        self.assertIn('Content-Type', response.headers)
        self.assertEqual(response.content, '{"message": "success"}')
    
    @patch('urllib.request.urlopen')
    def test_post_request_success(self, mock_urlopen):
        # Mock response
        mock_response = Mock()
        mock_response.getcode.return_value = 200
        mock_response.read.return_value = b'{"data": "test"}'
        mock_response.headers = {'Content-Type': 'application/json'}
        mock_urlopen.return_value = mock_response
        
        response = self.client.post('https://httpbin.org/post', data={'key': 'value'})
        
        self.assertEqual(response.status, 200)
        self.assertIn('Content-Type', response.headers)
        self.assertEqual(response.content, '{"data": "test"}')
    
    @patch('urllib.request.urlopen')
    def test_post_json_request(self, mock_urlopen):
        # Mock response
        mock_response = Mock()
        mock_response.getcode.return_value = 200
        mock_response.read.return_value = b'{"json": "data"}'
        mock_response.headers = {'Content-Type': 'application/json'}
        mock_urlopen.return_value = mock_response
        
        response = self.client.post('https://httpbin.org/post', json_data={'key': 'value'})
        
        self.assertEqual(response.status, 200)
        self.assertIn('Content-Type', response.headers)
        self.assertEqual(response.content, '{"json": "data"}')
    
    @patch('urllib.request.urlopen')
    def test_put_request(self, mock_urlopen):
        # Mock response
        mock_response = Mock()
        mock_response.getcode.return_value = 200
        mock_response.read.return_value = b'{"updated": true}'
        mock_response.headers = {'Content-Type': 'application/json'}
        mock_urlopen.return_value = mock_response
        
        response = self.client.put('https://httpbin.org/put', json_data={'key': 'value'})
        
        self.assertEqual(response.status, 200)
        self.assertIn('Content-Type', response.headers)
        self.assertEqual(response.content, '{"updated": true}')
    
    @patch('urllib.request.urlopen')
    def test_delete_request(self, mock_urlopen):
        # Mock response
        mock_response = Mock()
        mock_response.getcode.return_value = 200
        mock_response.read.return_value = b'{"deleted": true}'
        mock_response.headers = {'Content-Type': 'application/json'}
        mock_urlopen.return_value = mock_response
        
        response = self.client.delete('https://httpbin.org/delete')
        
        self.assertEqual(response.status, 200)
        self.assertIn('Content-Type', response.headers)
        self.assertEqual(response.content, '{"deleted": true}')
    
    @patch('urllib.request.urlopen')
    def test_http_error_handling(self, mock_urlopen):
        # Mock HTTP error
        mock_error = Mock()
        mock_error.getcode.return_value = 404
        mock_error.read.return_value = b'{"error": "not found"}'
        mock_error.headers = {'Content-Type': 'application/json'}
        mock_urlopen.side_effect = [mock_error]
        
        response = self.client.get('https://httpbin.org/status/404')
        
        self.assertEqual(response.status, 404)
        self.assertIn('Content-Type', response.headers)
        self.assertEqual(response.content, '{"error": "not found"}')
    
    @patch('urllib.request.urlopen')
    def test_json_parsing(self, mock_urlopen):
        # Mock response
        mock_response = Mock()
        mock_response.getcode.return_value = 200
        mock_response.read.return_value = b'{"test": "value"}'
        mock_response.headers = {'Content-Type': 'application/json'}
        mock_urlopen.return_value = mock_response
        
        response = self.client.get('https://httpbin.org/get')
        json_data = response.json()
        
        self.assertEqual(json_data, {"test": "value"})
    
    def test_base_url_functionality(self):
        client = SimpleHTTPClient(base_url='https://httpbin.org')
        full_url = client._build_url('/get')
        
        self.assertEqual(full_url, 'https://httpbin.org/get')


class TestHTTPResponse(unittest.TestCase):
    
    def test_repr(self):
        response = HTTPResponse(200, {'Content-Type': 'application/json'}, 'test', b'test')
        repr_str = repr(response)
        
        self.assertIn('status=200', repr_str)
        self.assertIn('headers=', repr_str)
        self.assertIn('content_length=4', repr_str)


if __name__ == '__main__':
    unittest.main()