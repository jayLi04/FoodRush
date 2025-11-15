/*
  # FoodRush Initial Database Schema
  1. Purpose
    - Create complete database structure for FoodRush food ordering platform
    - Support customer, vendor, and admin roles
    - Handle orders, menu items, and vendor management
  2. Tables Created
    - users: Customer, vendor, and admin accounts with authentication
    - vendors: Vendor business profiles with approval workflow
    - menu_items: Food items offered by vendors
    - orders: Customer orders with payment tracking
    - order_items: Individual items within orders
    - notifications: User notification system
  3. Security
    - RLS enabled on all tables
    - Policies configured for role-based access control
    - Secure authentication integration
*/

-- Users Table
CREATE TABLE IF NOT EXISTS users (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    email text UNIQUE NOT NULL,
    password_hash text NOT NULL,
    name text NOT NULL,
    role text NOT NULL CHECK (role IN ('customer', 'vendor', 'admin')),
    phone text,
    created_at timestamptz DEFAULT now(),
    updated_at timestamptz DEFAULT now()
);

ALTER TABLE users ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can view own data"
    ON users FOR SELECT
    USING (auth.uid() = id);

CREATE POLICY "Users can update own data"
    ON users FOR UPDATE
    USING (auth.uid() = id);

-- Vendors Table
CREATE TABLE IF NOT EXISTS vendors (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id uuid UNIQUE NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    business_name text NOT NULL,
    description text,
    phone text,
    gcash_qr text,
    status text NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'approved', 'rejected')),
    created_at timestamptz DEFAULT now(),
    updated_at timestamptz DEFAULT now()
);

ALTER TABLE vendors ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Vendors can view own profile"
    ON vendors FOR SELECT
    USING (auth.uid() = user_id);

CREATE POLICY "Vendors can update own profile"
    ON vendors FOR UPDATE
    USING (auth.uid() = user_id);

CREATE POLICY "Customers can view approved vendors"
    ON vendors FOR SELECT
    USING (status = 'approved');

-- Menu Items Table
CREATE TABLE IF NOT EXISTS menu_items (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    vendor_id uuid NOT NULL REFERENCES vendors(id) ON DELETE CASCADE,
    name text NOT NULL,
    description text,
    price decimal(10, 2) NOT NULL DEFAULT 0.00,
    category text,
    image_url text,
    available boolean DEFAULT true,
    created_at timestamptz DEFAULT now(),
    updated_at timestamptz DEFAULT now()
);

ALTER TABLE menu_items ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Vendors can manage own menu items"
    ON menu_items FOR ALL
    USING (vendor_id IN (SELECT id FROM vendors WHERE user_id = auth.uid()));

CREATE POLICY "Anyone can view available menu items"
    ON menu_items FOR SELECT
    USING (available = true);

-- Orders Table
CREATE TABLE IF NOT EXISTS orders (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    customer_id uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    vendor_id uuid NOT NULL REFERENCES vendors(id) ON DELETE CASCADE,
    total_amount decimal(10, 2) NOT NULL DEFAULT 0.00,
    payment_method text NOT NULL CHECK (payment_method IN ('cash', 'gcash')),
    payment_confirmed boolean DEFAULT false,
    payment_proof text,
    status text NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'confirmed', 'preparing', 'ready', 'completed', 'cancelled')),
    pickup_code text,
    created_at timestamptz DEFAULT now(),
    updated_at timestamptz DEFAULT now()
);

ALTER TABLE orders ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Customers can view own orders"
    ON orders FOR SELECT
    USING (auth.uid() = customer_id);

CREATE POLICY "Customers can create orders"
    ON orders FOR INSERT
    WITH CHECK (auth.uid() = customer_id);

CREATE POLICY "Vendors can view own orders"
    ON orders FOR SELECT
    USING (vendor_id IN (SELECT id FROM vendors WHERE user_id = auth.uid()));

CREATE POLICY "Vendors can update own orders"
    ON orders FOR UPDATE
    USING (vendor_id IN (SELECT id FROM vendors WHERE user_id = auth.uid()));

-- Order Items Table
CREATE TABLE IF NOT EXISTS order_items (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    order_id uuid NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    menu_item_id uuid NOT NULL REFERENCES menu_items(id) ON DELETE CASCADE,
    quantity integer NOT NULL DEFAULT 1,
    price decimal(10, 2) NOT NULL DEFAULT 0.00
);

ALTER TABLE order_items ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can view order items for their orders"
    ON order_items FOR SELECT
    USING (
        order_id IN (
            SELECT id FROM orders 
            WHERE customer_id = auth.uid() 
            OR vendor_id IN (SELECT id FROM vendors WHERE user_id = auth.uid())
        )
    );

CREATE POLICY "Customers can create order items"
    ON order_items FOR INSERT
    WITH CHECK (
        order_id IN (SELECT id FROM orders WHERE customer_id = auth.uid())
    );

-- Notifications Table
CREATE TABLE IF NOT EXISTS notifications (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title text NOT NULL,
    message text NOT NULL,
    type text,
    read_status boolean DEFAULT false,
    created_at timestamptz DEFAULT now()
);

ALTER TABLE notifications ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can view own notifications"
    ON notifications FOR SELECT
    USING (auth.uid() = user_id);

CREATE POLICY "Users can update own notifications"
    ON notifications FOR UPDATE
    USING (auth.uid() = user_id);

-- Create indexes for performance
CREATE INDEX idx_vendors_user_id ON vendors(user_id);
CREATE INDEX idx_vendors_status ON vendors(status);
CREATE INDEX idx_menu_items_vendor_id ON menu_items(vendor_id);
CREATE INDEX idx_orders_customer_id ON orders(customer_id);
CREATE INDEX idx_orders_vendor_id ON orders(vendor_id);
CREATE INDEX idx_order_items_order_id ON order_items(order_id);
CREATE INDEX idx_notifications_user_id ON notifications(user_id);
