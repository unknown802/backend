import urllib.request
import json
import traceback

print("Testing direct POST to /api/chat...")
data = json.dumps({
    "user_query": "hi",
    "is_crack_detected": False,
    "severity_score": 0,
    "user_role": "CITIZEN",
    "platform_context": "Web App"
}).encode('utf-8')

req = urllib.request.Request(
    'http://127.0.0.1:8000/api/chat',
    data=data,
    headers={'Content-Type': 'application/json'},
    method='POST'
)

try:
    resp = urllib.request.urlopen(req)
    print("SUCCESS: ", resp.status)
    print(resp.read().decode())
except urllib.error.HTTPError as e:
    print(f"FAILED WITH HTTP ERROR: {e.code}")
    print(e.read().decode())
except Exception as e:
    print(f"FAILED WITH GENERIC ERROR: {e}")
    traceback.print_exc()
