import urllib.request
import json

def test_chat(url):
    print(f"Testing POST to {url}...")
    data = json.dumps({
        "user_query": "hi",
        "is_crack_detected": False,
        "severity_score": 0,
        "user_role": "CITIZEN",
        "platform_context": "Web App"
    }).encode('utf-8')

    req = urllib.request.Request(
        url,
        data=data,
        headers={'Content-Type': 'application/json'},
        method='POST'
    )

    try:
        resp = urllib.request.urlopen(req)
        print(f"SUCCESS ({resp.status}):")
        print(resp.read().decode())
        print("-" * 40)
    except urllib.error.HTTPError as e:
        print(f"HTTP ERROR ({e.code}):")
        print(e.read().decode())
        print("-" * 40)
    except Exception as e:
        print(f"CONNECTION ERROR:\n{e}")
        print("-" * 40)

test_chat("http://127.0.0.1:8000/api/chat")
test_chat("http://localhost:8000/api/chat")
test_chat("http://127.0.0.1:8080/api/chat") # Test Vite Dev Server proxy
