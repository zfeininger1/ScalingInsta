# TikTok Account Setup Guide

## Quick Summary
Create 2 TikTok accounts using **email variants/aliases** since TikTok requires unique emails per account.

---

## Email Strategy

Since TikTok doesn't allow the same email for multiple accounts, use one of these methods:

### Option 1: Gmail Plus Addressing (Recommended)
Gmail allows you to add `+anything` after your username:
- **Account 1**: `yourname@gmail.com`
- **Account 2**: `yourname+tiktok2@gmail.com`

Both emails deliver to the **same inbox**, but TikTok sees them as different.

### Option 2: Gmail Dot Variants
Gmail ignores dots in email addresses:
- **Account 1**: `yourname@gmail.com`
- **Account 2**: `your.name@gmail.com` or `y.our.name@gmail.com`

All deliver to the same inbox.

### Option 3: Separate Email
- Use a completely different email address
- Set up email forwarding to your main inbox

---

## Step-by-Step Instructions

### On Mobile (Required)

#### Step 1: Create First TikTok Account

1. **Download TikTok app** from App Store/Play Store
2. **Open TikTok** → Tap **"Me"** (profile icon)
3. **Tap "Sign up"**
4. Choose **"Use email"**
5. **Enter your primary email**: `yourname@gmail.com`
6. **Create a password**
7. **Choose a username** (e.g., `animalfacts_hub`)
8. Add **date of birth**
9. **Verify email** (check your inbox for verification code)
10. Complete profile:
    - Add profile picture
    - Write bio
    - Select interests

#### Step 2: Create Second TikTok Account

1. **In TikTok app**, tap **"Me"** (profile icon)
2. **Tap your username** at the top
3. **Tap "Add account"**
4. Choose **"Sign up"**
5. Choose **"Use email"**
6. **Enter email variant**: `yourname+tiktok2@gmail.com`
   - Or use dot variant: `your.name@gmail.com`
7. **Create a password** (can be same or different)
8. **Choose a username** (e.g., `critterverse_tv`)
9. Add **date of birth**
10. **Verify email** (check same inbox for verification code)
11. Complete profile

#### Step 3: Switch Between Accounts

- Tap **"Me"** → Tap your **username**
- Select the account you want to switch to
- TikTok typically allows up to 3 accounts per device

---

## Upgrade Both to Business Accounts (REQUIRED for API)

For **EACH** of your 2 TikTok accounts:

1. **Go to Settings**
   - Tap "Me" → Menu (three lines, top right)
   - Tap **"Settings and privacy"**

2. **Switch to Business Account**
   - Tap **"Manage account"**
   - Tap **"Switch to Business Account"**
   - Choose **category** for your content (e.g., "Education", "Entertainment")

3. **Complete Business Profile**
   - Add business email (can use the same variants)
   - Add contact information if desired
   - Complete setup

4. **Verify it's a Business Account**
   - Settings → Account should show "Business Account"
   - You should now see **"Analytics"** tab on your profile

---

## Getting TikTok Account Information

You'll need these details for API integration:

### Username
- Visible on your profile (e.g., `@animalfacts_hub`)
- Also appears in the profile URL

### Account/User ID
TikTok's User ID is less straightforward. Methods to get it:

#### Method 1: TikTok Developer Portal
1. Apply for TikTok Developer account
2. Use the Login Kit to get user information
3. The `open_id` or `union_id` will be your user identifier

#### Method 2: Third-Party Tools
- Use tools like "TikTok User ID Finder"
- Enter your username to get the numeric User ID

#### Method 3: From Profile URL
- Share your profile
- The URL might contain your User ID
- Format: `tiktok.com/@username` or `tiktok.com/user/ID`

---

## Phone Number Verification

TikTok may require phone verification for both accounts.

**Good news**: You can use the **same phone number** for multiple TikTok accounts!
- Each account will need separate verification
- You'll receive different verification codes

If TikTok asks for phone verification:
1. Enter your phone number
2. Wait for SMS code
3. Enter the code
4. Complete verification

---

## Checklist

- [ ] Email variant planned (e.g., `+tiktok2` or dot variant)
- [ ] First TikTok account created with primary email
- [ ] Second TikTok account created with email variant
- [ ] Both accounts upgraded to Business accounts
- [ ] Username #1 documented
- [ ] Username #2 documented
- [ ] User ID #1 obtained (if possible)
- [ ] User ID #2 obtained (if possible)

---

## TikTok API Access (Advanced)

To use TikTok's API for your dashboard:

1. **Apply for TikTok Developer Account**
   - Go to [TikTok Developers](https://developers.tiktok.com/)
   - Sign up with your TikTok account
   - Complete developer application

2. **Create an App**
   - Go to Developer Portal
   - Create new app
   - Add required information
   - Request API access

3. **API Approval** (May take time)
   - TikTok reviews API access requests
   - Personal/small projects may have limitations
   - Business API requires approval

4. **Alternative: Web Scraping**
   - If API access is denied or delayed
   - Use web scraping for basic data
   - Public profile information is accessible
   - Be mindful of TikTok's Terms of Service

---

## Troubleshooting

**Q: TikTok says my email is already in use**  
A: Make sure you're using a variant (like `+tiktok2` or dots). If using the exact same email, it won't work.

**Q: Gmail plus addressing isn't working**  
A: Try the dot variant method instead: `your.name@gmail.com`

**Q: I can't find the "Switch to Business Account" option**  
A: Make sure:
- Your account is at least a few days old
- You have a complete profile
- Your country supports TikTok Business accounts
- App is updated to latest version

**Q: What if I need more than 2 accounts?**  
A: You can create more variant emails:
- `yourname+tiktok3@gmail.com`
- `y.o.u.r.n.a.m.e@gmail.com`
- Or use a secondary email provider

**Q: TikTok API access was denied**  
A: You can still build a dashboard using:
- Public profile scraping
- Manual data entry
- Third-party TikTok analytics tools

---

## Next Steps

After completing this guide:
1. Document both TikTok usernames in [`social_accounts.md`](file:///Users/zacharyfeininger/Desktop/aws/ScalingInsta/docs/social_accounts.md)
2. Apply for TikTok Developer account (optional, for API)
3. Begin dashboard development with available accounts
4. Test posting videos to both accounts
