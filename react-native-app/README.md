# FitSense Wardrobe - React Native App

A beautiful React Native app with Apple-style UI for managing your digital wardrobe using AI-powered clothing detection and segmentation.

## Features

- 📸 **Upload Outfits**: Take photos or choose from gallery
- 🤖 **AI Detection**: Automatically detects clothing items (tshirts, jeans, shoes)
- ✂️ **Smart Segmentation**: Extracts individual clothing items with transparent backgrounds
- 🎨 **Attribute Classification**: Identifies colors and patterns
- 👔 **Digital Wardrobe**: Organize and browse your clothing collection
- 🍎 **Apple-Style UI**: Beautiful iOS-inspired design

## Setup

### Prerequisites

- Node.js (v16 or higher)
- npm or yarn
- Expo CLI (`npm install -g expo-cli`)
- Python backend running on port 8000

### Installation

1. Install dependencies:
```bash
cd react-native-app
npm install
```

2. Update API URL:
   - Open `screens/UploadScreen.js`
   - Replace `YOUR_IP_ADDRESS` with your computer's IP address
   - Do the same in `screens/ResultsScreen.js` and `screens/WardrobeScreen.js`

3. Start the app:
```bash
npm start
```

4. Run on device:
   - **iOS**: Press `i` in terminal or scan QR code with Expo Go app
   - **Android**: Press `a` in terminal or scan QR code with Expo Go app

## Backend Setup

Make sure your Python backend is running:

```bash
# In the main project directory
python api.py
```

The API should be accessible at `http://YOUR_IP_ADDRESS:8000`

## Project Structure

```
react-native-app/
├── App.js                 # Main app with navigation
├── screens/
│   ├── UploadScreen.js    # Upload & camera screen
│   ├── ProcessingScreen.js # Processing indicator
│   ├── ResultsScreen.js    # Results display
│   └── WardrobeScreen.js  # Wardrobe browser
├── package.json
└── app.json
```

## API Endpoints Used

- `POST /upload-outfit` - Upload and process outfit image
- `GET /wardrobe/{user_id}` - Get user's wardrobe
- `GET /wardrobe/{user_id}/summary` - Get wardrobe summary

## Design System

The app uses Apple's iOS design language:
- **Colors**: System colors (#007AFF, #34C759, etc.)
- **Typography**: SF Pro font family
- **Components**: Native iOS-style buttons and cards
- **Animations**: Smooth transitions and loading states

## Troubleshooting

### API Connection Issues
- Make sure your phone and computer are on the same WiFi network
- Update `YOUR_IP_ADDRESS` in all screen files
- Check firewall settings

### Image Upload Fails
- Verify backend is running
- Check API endpoint URL
- Ensure image format is supported (JPEG, PNG)

### Permissions
- Grant camera and photo library permissions when prompted
- Check device settings if permissions are denied

## License

MIT
