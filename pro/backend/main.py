from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime, timedelta
from jose import JWTError, jwt
from passlib.context import CryptContext
from supabase import create_client, Client
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="FoodRush API")

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security
SECRET_KEY = os.getenv("SECRET_KEY", "foodrush-secret-key-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 10080  # 7 days

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
security = HTTPBearer()

# Supabase Configuration
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_ANON_KEY")
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# Models
class UserRegister(BaseModel):
    email: EmailStr
    password: str
    name: str
    role: str  # 'customer' or 'vendor'
    phone: Optional[str] = None

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class VendorProfile(BaseModel):
    businessName: str
    description: Optional[str] = None
    phone: str
    gcashQR: str

class MenuItem(BaseModel):
    name: str
    description: Optional[str] = None
    price: float
    category: str
    available: bool = True

class OrderItem(BaseModel):
    menuItemId: str
    quantity: int
    price: float

class CreateOrder(BaseModel):
    vendorId: str
    items: List[OrderItem]
    paymentMethod: str  # 'cash' or 'gcash'
    totalAmount: float

class PaymentConfirmation(BaseModel):
    orderId: str
    paymentProof: Optional[str] = None

# Utility Functions
def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        token = credentials.credentials
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid authentication credentials")

# Routes

@app.get("/")
async def root():
    return {"message": "FoodRush API is running!", "version": "1.0.0"}

# Authentication Routes
@app.post("/api/auth/register")
async def register(user: UserRegister):
    try:
        # Check if user exists
        existing_user = supabase.table("users").select("*").eq("email", user.email).execute()
        if existing_user.data:
            raise HTTPException(status_code=400, detail="Email already registered")
        # Create user in Supabase Auth
        auth_response = supabase.auth.sign_up({
            "email": user.email,
            "password": user.password,
            "options": {
                "data": {
                    "name": user.name,
                    "role": user.role
                }
            }
        })
        if not auth_response.user:
            raise HTTPException(status_code=400, detail="Registration failed")
        # Create user in users table
        user_data = {
            "id": auth_response.user.id,
            "email": user.email,
            "name": user.name,
            "role": user.role,
            "phone": user.phone
        }
        supabase.table("users").insert(user_data).execute()
        # If vendor, create vendor profile
        if user.role == "vendor":
            vendor_data = {
                "user_id": auth_response.user.id,
                "business_name": user.name,
                "status": "pending"
            }
            supabase.table("vendors").insert(vendor_data).execute()
        token = create_access_token({"sub": user.email, "role": user.role, "user_id": auth_response.user.id})
        return {
            "success": True,
            "message": "Registration successful",
            "token": token,
            "user": {
                "id": auth_response.user.id,
                "email": user.email,
                "name": user.name,
                "role": user.role
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/auth/login")
async def login(user: UserLogin):
    try:
        # Sign in with Supabase Auth
        auth_response = supabase.auth.sign_in_with_password({
            "email": user.email,
            "password": user.password
        })
        if not auth_response.user:
            raise HTTPException(status_code=401, detail="Invalid credentials")
        # Get user data from users table
        user_data = supabase.table("users").select("*").eq("id", auth_response.user.id).single().execute()
        if not user_data.data:
            raise HTTPException(status_code=404, detail="User not found")
        token = create_access_token({
            "sub": user_data.data["email"],
            "role": user_data.data["role"],
            "user_id": user_data.data["id"]
        })
        return {
            "success": True,
            "token": token,
            "user": {
                "id": user_data.data["id"],
                "email": user_data.data["email"],
                "name": user_data.data["name"],
                "role": user_data.data["role"]
            }
        }
    except Exception as e:
        raise HTTPException(status_code=401, detail="Invalid credentials")

# Vendor Routes
@app.put("/api/vendor/profile")
async def update_vendor_profile(profile: VendorProfile, payload: dict = Depends(verify_token)):
    try:
        user_id = payload["user_id"]
        update_data = {
            "business_name": profile.businessName,
            "description": profile.description,
            "phone": profile.phone,
            "gcash_qr": profile.gcashQR
        }
        supabase.table("vendors").update(update_data).eq("user_id", user_id).execute()
        return {"success": True, "message": "Profile updated"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/vendor/menu")
async def get_vendor_menu(payload: dict = Depends(verify_token)):
    try:
        user_id = payload["user_id"]
        vendor = supabase.table("vendors").select("id").eq("user_id", user_id).single().execute()
        if not vendor.data:
            raise HTTPException(status_code=404, detail="Vendor not found")
        menu_items = supabase.table("menu_items").select("*").eq("vendor_id", vendor.data["id"]).execute()
        return {"success": True, "menuItems": menu_items.data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/vendor/menu")
async def add_menu_item(item: MenuItem, payload: dict = Depends(verify_token)):
    try:
        user_id = payload["user_id"]
        vendor = supabase.table("vendors").select("id").eq("user_id", user_id).single().execute()
        if not vendor.data:
            raise HTTPException(status_code=404, detail="Vendor not found")
        menu_data = {
            "vendor_id": vendor.data["id"],
            "name": item.name,
            "description": item.description,
            "price": item.price,
            "category": item.category,
            "available": item.available
        }
        supabase.table("menu_items").insert(menu_data).execute()
        return {"success": True, "message": "Menu item added"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/vendor/orders")
async def get_vendor_orders(payload: dict = Depends(verify_token)):
    try:
        user_id = payload["user_id"]
        vendor = supabase.table("vendors").select("id").eq("user_id", user_id).single().execute()
        orders = supabase.table("orders").select("*, users(name)").eq("vendor_id", vendor.data["id"]).order("created_at", desc=True).execute()
        return {"success": True, "orders": orders.data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Customer Routes
@app.get("/api/customer/vendors")
async def get_approved_vendors():
    try:
        vendors = supabase.table("vendors").select("*, users(name)").eq("status", "approved").execute()
        return {"success": True, "vendors": vendors.data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/customer/vendor/{vendor_id}/menu")
async def get_vendor_menu_customer(vendor_id: str):
    try:
        menu_items = supabase.table("menu_items").select("*").eq("vendor_id", vendor_id).eq("available", True).execute()
        return {"success": True, "menuItems": menu_items.data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/customer/orders")
async def create_order(order: CreateOrder, payload: dict = Depends(verify_token)):
    try:
        customer_id = payload["user_id"]
        order_data = {
            "customer_id": customer_id,
            "vendor_id": order.vendorId,
            "total_amount": order.totalAmount,
            "payment_method": order.paymentMethod,
            "status": "pending"
        }
        new_order = supabase.table("orders").insert(order_data).execute()
        order_id = new_order.data[0]["id"]
        # Add order items
        for item in order.items:
            item_data = {
                "order_id": order_id,
                "menu_item_id": item.menuItemId,
                "quantity": item.quantity,
                "price": item.price
            }
            supabase.table("order_items").insert(item_data).execute()
        return {"success": True, "message": "Order created", "orderId": order_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/customer/orders")
async def get_customer_orders(payload: dict = Depends(verify_token)):
    try:
        customer_id = payload["user_id"]
        orders = supabase.table("orders").select("*, vendors(business_name)").eq("customer_id", customer_id).order("created_at", desc=True).execute()
        # Get order items for each order
        for order in orders.data:
            items = supabase.table("order_items").select("*, menu_items(name)").eq("order_id", order["id"]).execute()
            order["items"] = items.data
        return {"success": True, "orders": orders.data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/customer/orders/{order_id}/confirm-payment")
async def confirm_payment(order_id: str, confirmation: PaymentConfirmation, payload: dict = Depends(verify_token)):
    try:
        customer_id = payload["user_id"]
        update_data = {
            "payment_confirmed": True,
            "payment_proof": confirmation.paymentProof,
            "status": "confirmed"
        }
        supabase.table("orders").update(update_data).eq("id", order_id).eq("customer_id", customer_id).execute()
        return {"success": True, "message": "Payment confirmed"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
