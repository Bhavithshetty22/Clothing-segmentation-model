# Quick Start Guide

## ✅ IP Address Configured!

Your IP address (`192.168.1.105`) has been automatically configured in all files.

## Step 1: Install Dependencies

```bash
cd react-native-app
npm install
```

## Step 2: Start Backend API

In the main project directory:
```bash
python api.py
```

You should see:
```
🚀 API Server Starting...
📱 Mobile app should connect to: http://192.168.1.105:8000
```

## Step 3: Start React Native App

```bash
npm start
```

Then:
- Press `i` for iOS simulator
- Press `a` for Android emulator  
- Scan QR code with **Expo Go** app on your phone

## Step 4: Test the App

1. Open the app on your phone
2. Tap **"Add Item"** tab
3. Choose **"Take Photo"** or **"Choose from Library"**
4. Select/take a photo of an outfit
5. Tap **"Process & Add to Wardrobe"**
6. Wait for processing (takes 10-30 seconds)
7. View results with detected items!

## Important Notes

- **Same WiFi**: Make sure your phone and computer are on the same WiFi network
- **Firewall**: Windows Firewall may block port 8000 - allow it if prompted
- **Permissions**: Grant camera/photo permissions when asked

## Troubleshooting

### Can't connect to API
- Verify both devices are on same WiFi
- Check firewall isn't blocking port 8000
- Try restarting the API server

### Images not loading
- Check API is running
- Verify backend processed the image successfully
- Check console for errors

### App crashes
- Check all dependencies installed: `npm install`
- Make sure Expo Go app is up to date
- Check React Native version compatibility

## Need Help?

Check the main `README.md` for more details!
