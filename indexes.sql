-- ====== COMPREHENSIVE INDEXES FOR ALL TABLES ======
-- Note: Primary keys automatically have indexes, but we'll add indexes for:
-- - Foreign keys (for faster joins)
-- - Frequently queried columns (names, dates, etc.)
-- - Columns used in WHERE clauses
-- - Columns used in ORDER BY
-- - Composite indexes for common query patterns

-- ====== MANUFACTURER TABLE INDEXES ======
CREATE INDEX IF NOT EXISTS idx_manufacturer_name ON manufacturer(name);
CREATE INDEX IF NOT EXISTS idx_manufacturer_address ON manufacturer(address);

-- ====== DRUG_GROUP TABLE INDEXES ======
CREATE INDEX IF NOT EXISTS idx_drug_group_name ON drug_group(group_name);
CREATE INDEX IF NOT EXISTS idx_drug_group_requires_prescription ON drug_group(requires_prescription);

-- ====== DRUG TABLE INDEXES ======
-- Foreign keys
CREATE INDEX IF NOT EXISTS idx_drug_group_id ON drug(group_id);
CREATE INDEX IF NOT EXISTS idx_drug_manufacturer_id ON drug(manufacturer_id);
-- Frequently queried columns
CREATE INDEX IF NOT EXISTS idx_drug_name ON drug(name);
CREATE INDEX IF NOT EXISTS idx_drug_expiration_date ON drug(expiration_date);
CREATE INDEX IF NOT EXISTS idx_drug_requires_prescription ON drug(requires_prescription);
CREATE INDEX IF NOT EXISTS idx_drug_quantity ON drug(quantity);
CREATE INDEX IF NOT EXISTS idx_drug_price_per_unit ON drug(price_per_unit);
-- Composite indexes for common queries
CREATE INDEX IF NOT EXISTS idx_drug_quantity_expiration ON drug(quantity, expiration_date);
CREATE INDEX IF NOT EXISTS idx_drug_group_prescription ON drug(group_id, requires_prescription);

-- ====== DRUG_BATCH TABLE INDEXES ======
-- Foreign keys
CREATE INDEX IF NOT EXISTS idx_drug_batch_drug_id ON drug_batch(drug_id);
-- Frequently queried columns
CREATE INDEX IF NOT EXISTS idx_drug_batch_batch_number ON drug_batch(batch_number);
CREATE INDEX IF NOT EXISTS idx_drug_batch_production_date ON drug_batch(production_date);
CREATE INDEX IF NOT EXISTS idx_drug_batch_expiration_date ON drug_batch(expiration_date);
-- Composite indexes
CREATE INDEX IF NOT EXISTS idx_drug_batch_drug_expiration ON drug_batch(drug_id, expiration_date);

-- ====== CLIENT TABLE INDEXES ======
CREATE INDEX IF NOT EXISTS idx_client_full_name ON client(full_name);
CREATE INDEX IF NOT EXISTS idx_client_passport_number ON client(passport_number);
CREATE INDEX IF NOT EXISTS idx_client_passport_series ON client(passport_series);
CREATE INDEX IF NOT EXISTS idx_client_address ON client(address);
-- Composite index for passport lookups
CREATE INDEX IF NOT EXISTS idx_client_passport ON client(passport_series, passport_number);

-- ====== CONTACT_INFO TABLE INDEXES ======
-- Foreign keys
CREATE INDEX IF NOT EXISTS idx_contact_info_client_id ON contact_info(client_id);
-- Frequently queried columns
CREATE INDEX IF NOT EXISTS idx_contact_info_phone ON contact_info(phone);
CREATE INDEX IF NOT EXISTS idx_contact_info_email ON contact_info(email);

-- ====== PRESCRIPTION TABLE INDEXES ======
-- Foreign keys
CREATE INDEX IF NOT EXISTS idx_prescription_client_id ON prescription(client_id);
-- Frequently queried columns
CREATE INDEX IF NOT EXISTS idx_prescription_number ON prescription(prescription_number);
CREATE INDEX IF NOT EXISTS idx_prescription_issue_date ON prescription(issue_date);
-- Composite index for client prescriptions
CREATE INDEX IF NOT EXISTS idx_prescription_client_date ON prescription(client_id, issue_date);

-- ====== PRESCRIPTION_DETAIL TABLE INDEXES ======
-- Foreign keys
CREATE INDEX IF NOT EXISTS idx_prescription_detail_prescription_id ON prescription_detail(prescription_id);
CREATE INDEX IF NOT EXISTS idx_prescription_detail_drug_id ON prescription_detail(drug_id);
-- Composite index for prescription-drug lookups
CREATE INDEX IF NOT EXISTS idx_prescription_detail_prescription_drug ON prescription_detail(prescription_id, drug_id);

-- ====== DISCOUNT_TYPE TABLE INDEXES ======
CREATE INDEX IF NOT EXISTS idx_discount_type_name ON discount_type(discount_name);
CREATE INDEX IF NOT EXISTS idx_discount_type_percent ON discount_type(discount_percent);

-- ====== ORDERS TABLE INDEXES ======
-- Foreign keys
CREATE INDEX IF NOT EXISTS idx_orders_client_id ON orders(client_id);
CREATE INDEX IF NOT EXISTS idx_orders_discount_id ON orders(discount_id);
-- Frequently queried columns (for reports and queries)
CREATE INDEX IF NOT EXISTS idx_orders_order_date ON orders(order_date);
CREATE INDEX IF NOT EXISTS idx_orders_total_before_discount ON orders(total_before_discount);
CREATE INDEX IF NOT EXISTS idx_orders_total_after_discount ON orders(total_after_discount);
-- Composite indexes for common queries
CREATE INDEX IF NOT EXISTS idx_orders_client_date ON orders(client_id, order_date);
CREATE INDEX IF NOT EXISTS idx_orders_date_total ON orders(order_date, total_after_discount);
-- Index for created_by_user_id
CREATE INDEX IF NOT EXISTS idx_orders_created_by_user ON orders(created_by_user_id);

-- ====== ORDER_DETAIL TABLE INDEXES ======
-- Foreign keys
CREATE INDEX IF NOT EXISTS idx_order_detail_order_id ON order_detail(order_id);
CREATE INDEX IF NOT EXISTS idx_order_detail_drug_id ON order_detail(drug_id);
CREATE INDEX IF NOT EXISTS idx_order_detail_prescription_id ON order_detail(prescription_id);
-- Composite indexes for common queries
CREATE INDEX IF NOT EXISTS idx_order_detail_order_drug ON order_detail(order_id, drug_id);
CREATE INDEX IF NOT EXISTS idx_order_detail_drug_order ON order_detail(drug_id, order_id);

-- ====== USERS TABLE INDEXES ======
CREATE INDEX IF NOT EXISTS idx_users_username ON users(username);
CREATE INDEX IF NOT EXISTS idx_users_role ON users(role);
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
CREATE INDEX IF NOT EXISTS idx_users_is_active ON users(is_active);
CREATE INDEX IF NOT EXISTS idx_users_created_at ON users(created_at);

-- ====== USER_SESSIONS TABLE INDEXES ======
CREATE INDEX IF NOT EXISTS idx_user_sessions_user_id ON user_sessions(user_id);
CREATE INDEX IF NOT EXISTS idx_user_sessions_token ON user_sessions(session_token);
CREATE INDEX IF NOT EXISTS idx_user_sessions_expires ON user_sessions(expires_at);
CREATE INDEX IF NOT EXISTS idx_user_sessions_user_expires ON user_sessions(user_id, expires_at);

-- ====== ADDITIONAL PERFORMANCE INDEXES ======
-- Index for finding available drugs (quantity > 0 and not expired)
CREATE INDEX IF NOT EXISTS idx_drug_available ON drug(quantity, expiration_date) 
WHERE quantity > 0 AND expiration_date >= CURRENT_DATE;

-- Index for finding expired drugs
CREATE INDEX IF NOT EXISTS idx_drug_expired ON drug(expiration_date) 
WHERE expiration_date < CURRENT_DATE;

-- Index for recent orders (last 6 months)
CREATE INDEX IF NOT EXISTS idx_orders_recent ON orders(order_date) 
WHERE order_date >= CURRENT_DATE - INTERVAL '6 months';

-- Index for orders from previous week
CREATE INDEX IF NOT EXISTS idx_orders_previous_week ON orders(order_date) 
WHERE order_date >= CURRENT_DATE - INTERVAL '7 days';

