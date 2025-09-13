-- Supabase Schema for Telegram Bots Admin Panel
-- Run these commands in your Supabase SQL editor

-- Create users table
CREATE TABLE users (
    user_id BIGINT PRIMARY KEY,
    username TEXT,
    first_name TEXT,
    last_name TEXT,
    join_date TIMESTAMPTZ DEFAULT NOW(),
    is_admin BOOLEAN DEFAULT FALSE,
    bot_type TEXT DEFAULT 'reseller'  -- 'reseller' or 'vip'
);

-- Create orders table
CREATE TABLE orders (
    order_id TEXT PRIMARY KEY,
    user_id BIGINT REFERENCES users(user_id),
    service_id TEXT,
    service_name TEXT,
    quantity INTEGER,
    price NUMERIC,
    cost NUMERIC DEFAULT 0,
    link TEXT,
    status TEXT,
    order_date TIMESTAMPTZ DEFAULT NOW(),
    bot_type TEXT DEFAULT 'reseller'  -- 'reseller' or 'vip'
);

-- Create user_balance table
CREATE TABLE user_balance (
    user_id BIGINT PRIMARY KEY REFERENCES users(user_id),
    coins NUMERIC DEFAULT 0,
    last_updated TIMESTAMPTZ DEFAULT NOW()
);

-- Create balance_transactions table
CREATE TABLE balance_transactions (
    transaction_id BIGSERIAL PRIMARY KEY,
    user_id BIGINT REFERENCES users(user_id),
    amount NUMERIC,
    transaction_type TEXT,
    reference_id TEXT,
    description TEXT,
    timestamp TIMESTAMPTZ DEFAULT NOW(),
    status TEXT,
    bot_type TEXT DEFAULT 'reseller'  -- 'reseller' or 'vip'
);

-- Create recharge_requests table
CREATE TABLE recharge_requests (
    request_id BIGSERIAL PRIMARY KEY,
    user_id BIGINT REFERENCES users(user_id),
    amount NUMERIC,
    payment_method TEXT,
    payment_details TEXT,
    request_date TIMESTAMPTZ DEFAULT NOW(),
    status TEXT DEFAULT 'pending',
    admin_id BIGINT REFERENCES users(user_id),
    processed_date TIMESTAMPTZ,
    bot_type TEXT DEFAULT 'reseller'  -- 'reseller' or 'vip'
);

-- Create admin_balance_logs table
CREATE TABLE admin_balance_logs (
    log_id BIGSERIAL PRIMARY KEY,
    admin_id BIGINT NOT NULL REFERENCES users(user_id),
    user_id BIGINT NOT NULL REFERENCES users(user_id),
    old_balance NUMERIC NOT NULL,
    new_balance NUMERIC NOT NULL,
    change_amount NUMERIC NOT NULL,
    reason TEXT,
    timestamp TIMESTAMPTZ DEFAULT NOW(),
    bot_type TEXT DEFAULT 'reseller'  -- 'reseller' or 'vip'
);

-- Create indexes for better performance
CREATE INDEX idx_users_bot_type ON users(bot_type);
CREATE INDEX idx_orders_bot_type ON orders(bot_type);
CREATE INDEX idx_orders_user_id ON orders(user_id);
CREATE INDEX idx_orders_status ON orders(status);
CREATE INDEX idx_balance_transactions_user_id ON balance_transactions(user_id);
CREATE INDEX idx_recharge_requests_bot_type ON recharge_requests(bot_type);
CREATE INDEX idx_recharge_requests_status ON recharge_requests(status);
CREATE INDEX idx_admin_balance_logs_admin_id ON admin_balance_logs(admin_id);

-- Insert sample data for testing (optional)
INSERT INTO users (user_id, username, first_name, last_name, is_admin, bot_type) VALUES 
(123456789, 'testuser', 'Test', 'User', false, 'reseller'),
(987654321, 'vipuser', 'VIP', 'User', false, 'vip');

INSERT INTO orders (order_id, user_id, service_id, service_name, quantity, price, cost, status, bot_type) VALUES 
('ORD001', 123456789, 'SVC001', 'Test Service', 5, 25.99, 20.50, 'completed', 'reseller'),
('ORD002', 987654321, 'SVC002', 'VIP Service', 3, 50.00, 35.00, 'pending', 'vip');

INSERT INTO user_balance (user_id, coins) VALUES 
(123456789, 100.50),
(987654321, 250.75);

INSERT INTO recharge_requests (user_id, amount, payment_method, payment_details, status, bot_type) VALUES 
(123456789, 50.00, 'paypal', 'test@example.com', 'pending', 'reseller'),
(987654321, 100.00, 'credit_card', '**** **** **** 1234', 'approved', 'vip');