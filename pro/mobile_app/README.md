## Setup Instructions

### Prerequisites
- Flutter SDK (latest stable version)
- Android Studio / Xcode
- Dart SDK

### Installation

1. Install Flutter dependencies:
```bash
flutter pub get
```

2. Configure API endpoint:
- Open `lib/services/api_service.dart`
- Update the `baseUrl` to your backend URL

3. Run the app:
```bash
# For Android
flutter run

# For iOS
flutter run -d ios

# For specific device
flutter devices
flutter run -d <device-id>
```

### Build for Production

```bash
# Android APK
flutter build apk --release

# Android App Bundle
flutter build appbundle --release

# iOS
flutter build ios --release
```

## Project Structure

```
lib/
├── main.dart                 # App entry point
├── screens/                  # UI Screens
│   ├── auth/                # Authentication screens
│   ├── customer/            # Customer app screens
│   └── vendor/              # Vendor app screens
├── services/                # API & Services
│   ├── api_service.dart
│   └── auth_service.dart
├── models/                  # Data models
└── widgets/                 # Reusable widgets
```

## Features

### Customer App
- Browse vendors
- View menus
- Place orders
- Payment confirmation (Cash/GCash)
- Order tracking
- Order history

### Vendor App
- Menu management
- Order management
- GCash QR upload
- Sales analytics
- Order notifications

## API Configuration

Update your backend URL in `lib/services/api_service.dart`:
```dart
static const String baseUrl = 'http://YOUR_IP:8000/api';
```

For local testing, use your computer's IP address instead of localhost.
