"""
Simple local server for testing the HTTP client error handling.
"""
from http.server import HTTPServer, BaseHTTPRequestHandler
import json
import urllib.parse


class TestHTTPRequestHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/get':
            # Handle GET request
            response_data = {
                'method': 'GET',
                'path': self.path,
                'headers': dict(self.headers),
            }
            self._send_json_response(200, response_data)
        elif self.path == '/error404':
            # Return 404 error
            self._send_json_response(404, {'error': 'Not Found', 'path': self.path})
        elif self.path == '/error500':
            # Return 500 error
            self._send_json_response(500, {'error': 'Internal Server Error'})
        else:
            # Return 404 for other paths
            self._send_json_response(404, {'error': 'Not Found'})
    
    def do_POST(self):
        if self.path == '/post':
            # Read request body
            content_length = int(self.headers.get('Content-Length', 0))
            post_data = self.rfile.read(content_length).decode('utf-8')
            
            try:
                json_data = json.loads(post_data) if post_data else {}
            except json.JSONDecodeError:
                json_data = {'raw_body': post_data}
            
            # Return the received data
            response_data = {
                'method': 'POST',
                'path': self.path,
                'headers': dict(self.headers),
                'received_data': json_data
            }
            self._send_json_response(200, response_data)
        else:
            self._send_json_response(404, {'error': 'Not Found'})
    
    def _send_json_response(self, status_code, data):
        self.send_response(status_code)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode('utf-8'))


def run_test_server():
    """Run a local test server for testing the HTTP client."""
    server_address = ('localhost', 8000)
    httpd = HTTPServer(server_address, TestHTTPRequestHandler)
    print(f"Starting test server on {server_address[0]}:{server_address[1]}")
    print("Press Ctrl+C to stop the server")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down the server...")
        httpd.server_close()


if __name__ == '__main__':
    run_test_server()