# Troubleshooting Guide

## Common Issues and Solutions

### 1. "Cannot find module" or "Module not found"

**Solution:**
```bash
cd react-native-app
npm install
```

### 2. "babel.config.js is missing"

**Fixed!** The file has been created. If you still see this error:
```bash
cd react-native-app
npm install
npm start -- --reset-cache
```

### 3. "Expo CLI not found"

**Solution:**
```bash
npm install -g expo-cli
# OR use npx instead:
npx expo start
```

### 4. "Metro bundler error" or "Unable to resolve module"

**Solution:**
```bash
cd react-native-app
rm -rf node_modules
npm install
npm start -- --reset-cache
```

### 5. "Port already in use"

**Solution:**
```bash
# Kill process on port 8081 (default Expo port)
# Windows:
netstat -ano | findstr :8081
taskkill /PID <PID> /F

# Then restart:
npm start
```

### 6. "Network request failed" (API connection)

**Check:**
- Backend API is running: `python api.py`
- IP address is correct in screen files (should be `192.168.1.105`)
- Phone and computer on same WiFi
- Firewall allows port 8000

### 7. "Cannot read property 'navigate' of undefined"

**Solution:** Make sure navigation is properly set up. The app structure is correct.

### 8. App crashes on startup

**Solution:**
```bash
cd react-native-app
npm install
npx expo start --clear
```

### 9. "Unable to resolve '@expo/vector-icons'"

**Solution:**
```bash
npm install @expo/vector-icons
```

### 10. "React Native version mismatch"

**Solution:**
```bash
cd react-native-app
npm install react-native@0.72.6
npm install react@18.2.0
```

## Step-by-Step Fresh Start

If nothing works, try a complete fresh start:

```bash
cd react-native-app

# Remove old files
rm -rf node_modules
rm -rf .expo
rm package-lock.json

# Reinstall
npm install

# Clear cache and start
npx expo start --clear
```

## Getting Help

If you're still having issues, please share:
1. The exact error message
2. What command you ran
3. Your Node.js version: `node --version`
4. Your npm version: `npm --version`
