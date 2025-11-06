import os
import requests

api_key = os.environ.get("GOOGLE_API_KEY")
url = "https://generativelanguage.googleapis.com/v1/models"

headers = {"x-goog-api-key": api_key}

response = requests.get(url, headers=headers)
print("Status:", response.status_code)

if response.ok:
    models = [m["name"] for m in response.json().get("models", [])]
    print("✅ Models available to your API key:")
    for m in models:
        print("-", m)
else:
    print("❌ Error:", response.text)
