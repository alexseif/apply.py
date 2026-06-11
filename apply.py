import os
import sys
import json
import hmac
import hashlib
import requests
from datetime import datetime, timezone

def generate_payload():
    # Fetch environment variables from GitHub Actions
    repo = os.environ.get("GITHUB_REPOSITORY")
    run_id = os.environ.get("GITHUB_RUN_ID")
    server_url = os.environ.get("GITHUB_SERVER_URL", "https://github.com")
    
    # Construct exact links required by the spec
    repository_link = f"{server_url}/{repo}"
    action_run_link = f"{server_url}/{repo}/actions/runs/{run_id}"
    
    # Target payload values
    payload = {
        "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z",
        "name": "Eskandar Ehab Fahim Seif",
        "email": "alex.seif@gmail.com", # Update to your target email if different
        "resume_link": "https://www.linkedin.com/in/alexseif", # Placeholder or actual link
        "repository_link": repository_link,
        "action_run_link": action_run_link
    }
    
    # Canonicalize: sorted keys, no whitespace separators, UTF-8 encoded
    canonical_json = json.dumps(payload, sort_keys=True, separators=(',', ':'))
    return canonical_json.encode('utf-8')

def sign_payload(data: bytes, secret: bytes) -> str:
    signature = hmac.new(secret, data, hashlib.sha256).hexdigest()
    return f"sha256={signature}"

def main():
    url = "https://b12.io/apply/submission"
    secret = b"hello-there-from-b12"
    
    try:
        body_bytes = generate_payload()
        signature_header = sign_payload(body_bytes, secret)
        
        headers = {
            "Content-Type": "application/json",
            "X-Signature-256": signature_header
        }
        
        print("Sending canonicalized payload...")
        response = requests.post(url, data=body_bytes, headers=headers)
        
        print(f"HTTP Status Code: {response.status_code}")
        print(f"Response Body: {response.text}")
        
        if response.status_code == 200:
            res_json = response.json()
            if res_json.get("success"):
                print("\n====================================================")
                print(f"SUBMISSION SUCCESSFUL!")
                print(f"Receipt: {res_json.get('receipt')}")
                print("====================================================\n")
            else:
                print("Failed status in response payload.")
                sys.exit(1)
        else:
            sys.exit(1)
            
    except Exception as e:
        print(f"Execution Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()