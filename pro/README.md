# FoodRush - Mobile Food Ordering Platform

> **AI vibe coded development by [Biela.dev](https://biela.dev/), powered by [TeachMeCode® Institute](https://teachmecode.ae/)**

## 🚀 Overview

**FoodRush** is a mobile-first food ordering platform designed exclusively for LPU-Cavite Campus featuring pickup-only orders with cash and GCash payment options.

### Stack
- **Backend**: Python (FastAPI) + Supabase
- **Mobile**: Flutter (iOS/Android)
- **Database**: Supabase (PostgreSQL)

---

## 📦 Project Structure

```
FoodRush/
├── backend/                 # Python FastAPI Backend
│   ├── main.py             # Main API server
│   ├── requirements.txt    # Python dependencies
│   └── .env               # Environment variables
├── mobile_app/             # Flutter Mobile App
│   ├── lib/
│   │   ├── main.dart
│   │   ├── screens/
│   │   └── services/
│   └── pubspec.yaml
├── supabase/
│   └── migrations/         # Database migrations
└── README.md
```

---

## 🛠️ Installation & Setup

### 1. **Backend (Python FastAPI)**

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment variables in .env
# Supabase credentials are already configured

# Run the server
python main.py

# Server runs at: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

---

### 2. **Database Setup (Supabase)**

The database schema is already set up in Supabase with the following tables:

**Database Schema includes:**
- `users` - Customer and Vendor accounts
- `vendors` - Vendor profiles and approval status
- `menu_items` - Food items
- `orders` - Order management
- `order_items` - Order details
- `notifications` - User notifications

All tables have Row Level Security (RLS) enabled for data protection.

---

### 3. **Mobile App (Flutter)**

```bash
cd mobile_app

# Install dependencies
flutter pub get

# Update API URL in lib/services/api_service.dart
# Change baseUrl to your backend URL (use your computer's IP for local testing)

# Run on Android
flutter run

# Run on iOS
flutter run -d ios

# Build for Production
flutter build apk --release  # Android
flutter build ios --release  # iOS
```

**Important:** Update the `baseUrl` in `mobile_app/lib/services/api_service.dart` to match your backend server address.

---

## 🎯 Features

### Customer App
- ✅ Browse approved vendors
- ✅ View vendor menus
- ✅ Add items to cart
- ✅ Place orders (Cash/GCash)
- ✅ Upload payment confirmation
- ✅ Track order status
- ✅ Order history

### Vendor App
- ✅ Dashboard with analytics
- ✅ Menu management (Add/Edit/Delete items)
- ✅ Order management
- ✅ Upload GCash QR code
- ✅ Order notifications
- ✅ Sales reports

---

## 🔐 Authentication

All endpoints (except registration and login) require JWT authentication:

```
Authorization: Bearer <token>
```

### Roles:
- **Customer** - Browse and order
- **Vendor** - Manage menu and orders

---

## 📱 Mobile App Screenshots

The Flutter app supports both iOS and Android with:
- Material Design components
- Smooth animations
- Real-time updates
- Image upload for QR codes
- Responsive layouts

---

## 🌐 API Endpoints

### Authentication
- `POST /api/auth/register` - User registration
- `POST /api/auth/login` - User login

### Customer
- `GET /api/customer/vendors` - Get approved vendors
- `GET /api/customer/vendor/{id}/menu` - Get vendor menu
- `POST /api/customer/orders` - Create order
- `GET /api/customer/orders` - Get customer orders
- `POST /api/customer/orders/{id}/confirm-payment` - Confirm payment

### Vendor
- `GET /api/vendor/orders` - Get vendor orders
- `GET /api/vendor/menu` - Get menu items
- `POST /api/vendor/menu` - Add menu item
- `PUT /api/vendor/profile` - Update vendor profile

Full API documentation: `http://localhost:8000/docs`

---

## 🔧 Configuration

### Environment Variables (.env)

```env
# Supabase
SUPABASE_URL=https://rpvglbsyaytmadjxlndv.supabase.co
SUPABASE_ANON_KEY=your_anon_key

# JWT Secret
SECRET_KEY=your-secret-key
```

---

## 🚀 Deployment

### Backend (FastAPI)
- Deploy on Heroku, AWS, DigitalOcean, or any VPS
- Use gunicorn for production

### Mobile App
- Publish to Google Play Store (Android)
- Publish to Apple App Store (iOS)

---

## 📝 License

This project was developed by **Biela.dev**, powered by **TeachMeCode® Institute**.

---

## 🤝 Support

For support and questions:
- Visit: [Biela.dev](https://biela.dev/)
- Learn more: [TeachMeCode® Institute](https://teachmecode.ae/)

---

## 🎓 Credits

**AI vibe coded development by [Biela.dev](https://biela.dev/), powered by [TeachMeCode® Institute](https://teachmecode.ae/)**

---

Happy Coding! 🚀
