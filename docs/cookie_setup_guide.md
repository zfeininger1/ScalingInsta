# YouTube Cookie Setup Guide (Selenium Method)

Since we are avoiding the Google Cloud API billing requirement, we will use **Browser Cookies** to authenticate.

## Prerequisite: Chrome Extension

1.  Open Chrome.
2.  Install the **"EditThisCookie"** or **"Get cookies.txt LOCALLY"** extension.
    *   *Recommended*: "EditThisCookie" allows exporting as JSON easily.

## Step 1: Export Cookies for Channel 1 (Minecraft)

1.  Open a **Incognito** or fresh Chrome window.
2.  Go to `https://studio.youtube.com`.
3.  **Sign in** to the Google Account for **Channel 1**.
    *   Ensure you select the correct Brand Account if asked.
4.  Once the Dashboard loads, click the **EditThisCookie** extension icon.
5.  Click the **Export** button (looks like an arrow pointing out door).
    *   This copies the cookies to your clipboard as JSON.
6.  Paste this into a file named `cookies_1.json` temporarily.

## Step 2: Export Cookies for Channel 2 (Satisfying)

1.  Open a **New** Incognito window (close the old one).
2.  Go to `https://studio.youtube.com`.
3.  **Sign in** to the Google Account for **Channel 2**.
4.  Click extension icon -> **Export**.
5.  Paste into `cookies_2.json`.

## Step 3: Create Secrets in AWS Info

You need to save these JSON strings into AWS Secrets Manager.

### Option A: Using AWS CLI (Terminal)

**For Channel 1:**
```bash
aws secretsmanager create-secret \
    --name youtube-channel-1-cookies \
    --description "Cookies for Minecraft Channel" \
    --secret-string file://cookies_1.json \
    --region us-east-1
```
*(If it says secret exists, use `update-secret` instead of `create-secret`)*

**For Channel 2:**
```bash
aws secretsmanager create-secret \
    --name youtube-channel-2-cookies \
    --description "Cookies for Satisfying Channel" \
    --secret-string file://cookies_2.json \
    --region us-east-1
```

### Option B: AWS Console

1.  Go to AWS Secrets Manager.
2.  Click "Store a new secret".
3.  Choose "Other type of secret".
4.  Key/Value pairs -> switch to **Plaintext**.
5.  Paste the content of `cookies_1.json`.
6.  Name it: `youtube-channel-1-cookies`.
7.  Repeat for Channel 2 (`youtube-channel-2-cookies`).

## Important Notes

*   **Expiration**: Cookies expire (usually after a few months or if you change password). If uploads fail, repeat this process to update the secrets.
*   **Safety**: Treat these JSON files like passwords. Delete `cookies_1.json` and `cookies_2.json` from your computer after creating the secrets.
