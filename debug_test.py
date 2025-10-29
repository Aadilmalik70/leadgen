import requests
import json

try:
    response = requests.get("http://localhost:8000/api/v1/emails", params={"client_id": 1, "limit": 5}, timeout=5)
    print(f"Status Code: {response.status_code}")
    print(f"Headers: {dict(response.headers)}")
    print(f"Response Text: {response.text[:500]}")
    if response.status_code != 200:
        try:
            print(f"JSON Error: {json.dumps(response.json(), indent=2)}")
        except:
            pass
except Exception as e:
    print(f"Exception: {e}")
