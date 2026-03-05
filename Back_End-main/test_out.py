import urllib.request
import json

try:
    req = urllib.request.Request(
        'http://127.0.0.1:8000/api/chat', 
        data=json.dumps({"user_query":"hi", "is_crack_detected":False, "severity_score":0, "user_role":"CITIZEN", "platform_context":"Web App"}).encode('utf-8'), 
        headers={'Content-Type':'application/json'}
    )
    result = urllib.request.urlopen(req, timeout=3).read().decode()
    with open("test_out.txt", "w") as f:
        f.write(result)
    print("DONE NO ERROR")
except Exception as e:
    with open("test_out.txt", "w") as f:
        f.write(f"Error: {e}")
    print("DONE WITH ERROR")
