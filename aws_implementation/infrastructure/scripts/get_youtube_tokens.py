import os
import json
import socket
from google_auth_oauthlib.flow import InstalledAppFlow
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request

# Scopes required for uploading and managing videos
SCOPES = [
    'https://www.googleapis.com/auth/youtube.upload',
    'https://www.googleapis.com/auth/youtube.force-ssl'
]

def get_tokens():
    """
    Shows the user how to get their client_secret.json, then runs the local server
    flow to get a refresh token.
    """
    print("="*60)
    print("YouTube API Refresh Token Generator")
    print("="*60)
    
    # 1. Check for client_secrets.json
    secret_file = 'client_secrets.json'
    if not os.path.exists(secret_file):
        print(f"\n[ERROR] '{secret_file}' not found in the current directory.")
        print("\nPlease go to Google Cloud Console -> APIs & Services -> Credentials.")
        print("Download the OAuth 2.0 Client ID JSON and save it here as 'client_secrets.json'.")
        return

    print(f"\n[INFO] Found '{secret_file}'. Starting authentication flow...")
    print("A browser window should open shortly. If not, click the link that appears below.")
    print("NOTE: You must log in with the account that owns the channel you want to upload to.")
    
    # 2. Run the flow
    try:
        flow = InstalledAppFlow.from_client_secrets_file(secret_file, SCOPES)
        # Use a fixed port if possible, or let it pick one
        creds = flow.run_local_server(port=8080, prompt='consent')
        
    except OSError as e:
        if "Address already in use" in str(e):
             print("\n[WARNING] Port 8080 is busy. Trying random port...")
             flow = InstalledAppFlow.from_client_secrets_file(secret_file, SCOPES)
             creds = flow.run_local_server(port=0, prompt='consent')
        else:
            raise e

    # 3. Output the result
    print("\n" + "="*60)
    print("SUCCESS! Here are your credentials.")
    print("Save these values entirely or copy the JSON below to AWS Secrets Manager.")
    print("="*60)

    result = {
        "client_id": creds.client_id,
        "client_secret": creds.client_secret,
        "refresh_token": creds.refresh_token
    }

    print(json.dumps(result, indent=2))
    print("="*60)
    print("\n[NEXT STEPS]")
    print("1. Go to AWS Secrets Manager.")
    print("2. Find the secret for this channel (e.g. 'youtube-channel-1-cookies').")
    print("3. Update the Secret Value with the JSON above (replace the old cookie JSON).")
    print("4. Repeat this process for your other channel if needed (run this script again and login with the other email).")

if __name__ == '__main__':
    # Install dependencies check
    try:
        import google_auth_oauthlib
    except ImportError:
        print("Please run: pip install google-auth-oauthlib google-auth-httplib2 google-api-python-client")
        exit(1)
        
    get_tokens()
