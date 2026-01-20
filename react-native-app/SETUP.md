# Quick Setup Guide

## Step 1: Install Dependencies

```bash
cd react-native-app
npm install
```

## Step 2: Update API URL

You need to replace `YOUR_IP_ADDRESS` with your computer's IP address in these files:

1. `screens/UploadScreen.js` (line 8)
2. `screens/ResultsScreen.js` (line 6)
3. `screens/WardrobeScreen.js` (line 8)

**Find your IP address:**
- **Windows**: Run `ipconfig` in CMD, look for IPv4 Address
- **Mac/Linux**: Run `ifconfig` or `ip addr`, look for inet address

Example: If your IP is `192.168.1.100`, change:
```javascript
const API_BASE_URL = 'http://YOUR_IP_ADDRESS:8000';
```
to:
```javascript
const API_BASE_URL = 'http://192.168.1.100:8000';
```

## Step 3: Start Backend

In the main project directory:
```bash
python api.py
```

The API will run on `http://0.0.0.0:8000`

## Step 4: Start React Native App

```bash
npm start
```

Then:
- Press `i` for iOS simulator
- Press `a` for Android emulator
- Scan QR code with Expo Go app on your phone

## Step 5: Test

1. Open the app
2. Tap "Add Item"
3. Choose "Take Photo" or "Choose from Library"
4. Select/take a photo
5. Tap "Process & Add to Wardrobe"
6. Wait for processing
7. View results!

## Troubleshooting

### Can't connect to API
- Make sure phone and computer are on same WiFi
- Check firewall isn't blocking port 8000
- Verify IP address is correct

### Images not loading
- Check API is running
- Verify image URLs in API response
- Check CORS settings (if needed)

### Permissions denied
- Grant camera/photo permissions in device settings
- Restart the app after granting permissions
