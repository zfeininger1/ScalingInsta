# Instagram Account Setup Guide

## Quick Summary
Create 2 Instagram accounts using the **same email address**. Instagram allows up to 5 accounts per email.

---

## Step-by-Step Instructions

### On Mobile (Recommended)

#### Step 1: First Account (or use existing)
If you don't already have an Instagram account:
1. Download Instagram app from App Store/Play Store
2. Open app → Sign up
3. Enter your email address
4. Choose a username (e.g., `animalfacts_hub`)
5. Create password
6. Add profile picture and bio
7. Complete setup

#### Step 2: Add Second Account
1. **Open Instagram app**
2. **Tap your profile picture** (bottom right)
3. **Tap your username** at the top of your profile
4. **Tap "+ Add account"** or **"Create new account"**
5. **Choose "Create new account"**

#### Step 3: Create Second Account
1. **Enter username** for second account (e.g., `critterverse_tv`)
2. When prompted for email: **Enter the SAME email as your first account**
   - Instagram will accept it!
3. **Create a password** (can be same or different from first account)
4. **Add profile picture** and complete bio
5. Finish setup

#### Step 4: Switch Between Accounts
- Tap your profile picture → Tap username dropdown
- Select the account you want to view
- Easy switching without logging in/out!

---

### Convert Both to Business Accounts (REQUIRED for API)

For **EACH** of your 2 accounts:

1. **Go to Settings**
   - Tap profile → Menu (three lines) → Settings

2. **Switch to Professional**
   - Tap **"Account"** → **"Switch to Professional Account"**
   - Choose **"Business"** (not Creator)

3. **Select Category**
   - Choose a category (e.g., "Art", "Entertainment", "Education")

4. **Complete Profile**
   - Add contact information
   - Finish setup

5. **Verify it's a Business Account**
   - Settings → Account → should see "Business" type
   - You should now see "Insights" on your profile

---

### Link Each Account to a Facebook Page (REQUIRED for API)

Instagram Graph API requires each account to be linked to a Facebook Page.

#### For EACH Instagram account:

1. **Create a Facebook Page** (if you don't have one)
   - Go to facebook.com → Create → Page
   - Choose page type: "Business or Brand"
   - Name it (e.g., "AnimalFactHub Page", "CritterVerseTV Page")
   - Add category and description
   - Create Page

2. **Link Instagram to Facebook Page**
   - In Instagram: Settings → Account → **"Linked accounts"**
   - Tap **"Facebook"**
   - Log in to Facebook if prompted
   - Select the Facebook Page to link
   - Confirm connection

3. **Verify the Connection**
   - Go to your Facebook Page
   - Settings → Instagram → should show your Instagram account linked

**IMPORTANT**: Each Instagram account should be linked to a DIFFERENT Facebook Page.

---

## Getting Instagram User IDs

After creating both accounts, you'll need the Instagram User IDs for API integration.

### Method 1: Using Instagram Graph API Explorer
1. Go to [Facebook Graph API Explorer](https://developers.facebook.com/tools/explorer/)
2. Select your Facebook App
3. Get User Access Token with `instagram_basic` permission
4. Make request: `GET /me/accounts` to get your Facebook Pages
5. For each Page, make request: `GET /{page-id}?fields=instagram_business_account`
6. The `instagram_business_account` field contains your Instagram User ID

### Method 2: From Facebook Business Settings
1. Go to [Facebook Business Settings](https://business.facebook.com/settings/)
2. Click **"Accounts"** → **"Instagram accounts"**
3. Your Instagram User IDs should be visible there

---

## Checklist

- [ ] First Instagram account created/identified
- [ ] Second Instagram account created with same email
- [ ] Both accounts converted to Business accounts
- [ ] Facebook Page #1 created and linked to Instagram Account #1
- [ ] Facebook Page #2 created and linked to Instagram Account #2
- [ ] Instagram User ID #1 documented
- [ ] Instagram User ID #2 documented

---

## Troubleshooting

**Q: Instagram won't let me use the same email**  
A: Make sure you're using the mobile app, not the website. The app is more reliable for adding multiple accounts with the same email.

**Q: I already have 5 Instagram accounts with this email**  
A: You'll need to remove one account or use a different email. Consider the email alias trick: `yourname+instagram@gmail.com`

**Q: Can't convert to Business account**  
A: Make sure you have a complete profile (bio, profile picture). Sometimes Instagram requires your account to be at least a few days old.

**Q: The Graph API Explorer shows access denied**  
A: Make sure your Facebook app has the Instagram product added and the necessary permissions approved.

---

## Next Steps

After completing this guide:
1. Document both Instagram usernames and User IDs in [`social_accounts.md`](file:///Users/zacharyfeininger/Desktop/aws/ScalingInsta/docs/social_accounts.md)
2. Proceed to TikTok account setup
3. Set up Facebook Developer account for Instagram API access
