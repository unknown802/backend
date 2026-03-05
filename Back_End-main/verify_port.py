import urllib.request
import json
import socket

def test_endpoint():
    try:
        # Check if port is open first
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        result = sock.connect_ex(('127.0.0.1', 8000))
        if result != 0:
            print("ERROR: Port 8000 is completely closed. No server is running.")
            return
        
        print("Port 8000 is OPEN. Sending POST request to /api/chat...")
        req = urllib.request.Request(
            "http://127.0.0.1:8000/api/chat",
            data=json.dumps({"user_query":"hi"}).encode('utf-8'),
            headers={'Content-Type': 'application/json'}
        )
        response = urllib.request.urlopen(req, timeout=5)
        print("SUCCESS:", response.read().decode('utf-8'))
    except Exception as e:
        print(f"HTTP REQUEST FAILED: {e}")

if __name__ == "__main__":
    test_endpoint()
