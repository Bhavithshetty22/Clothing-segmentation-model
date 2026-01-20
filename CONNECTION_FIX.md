# Connection Issue - Fixed!

## ✅ What I Fixed

1. **Added CORS middleware** - Allows React Native app to connect to API
2. **Added health check endpoint** - Tests connection before upload
3. **Improved error messages** - Better troubleshooting info

## 🔧 The Problem

The error "could not connect to the server" usually means:
- CORS blocking the connection (FIXED)
- API not running
- Wrong IP address
- Firewall blocking
- Different WiFi networks

## ✅ Solution Applied

### 1. CORS Support Added
The API now allows connections from any origin (for development).

### 2. Connection Test
The app now tests the connection before uploading.

### 3. Better Error Messages
You'll now see specific error messages telling you what to check.

## 🚀 How to Use

### Step 1: Restart Backend API
```bash
# Stop current API (Ctrl+C)
# Then restart:
python api.py
```

You should see:
```
🚀 API Server Starting...
📱 Mobile app should connect to: http://192.168.1.105:8000
```

### Step 2: Check Firewall
Windows may block port 8000. When you start the API, if Windows asks:
- Click "Allow access" or "Allow on private networks"

### Step 3: Verify Same WiFi
- Phone and computer must be on the **same WiFi network**
- Check WiFi name matches on both devices

### Step 4: Test Connection
The app will now automatically test the connection before uploading.

## 🐛 Still Having Issues?

### Check API is Running
```bash
# In PowerShell:
netstat -ano | findstr :8000
```
Should show: `LISTENING`

### Test API Manually
Open browser on your phone and go to:
```
http://192.168.1.105:8000/health
```
Should show: `{"status":"healthy","message":"API is running"}`

### Check IP Address
```bash
ipconfig | findstr IPv4
```
Should show: `192.168.1.105`

If different, update the IP in:
- `react-native-app/screens/UploadScreen.js`
- `react-native-app/screens/ResultsScreen.js`
- `react-native-app/screens/WardrobeScreen.js`

## 📱 Quick Test

1. Start API: `python api.py`
2. Open app on phone
3. Try uploading - you'll see better error messages now!
