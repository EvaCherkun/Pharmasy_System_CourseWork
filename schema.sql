CREATE TABLE manufacturer (
    manufacturer_id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    address VARCHAR(255),
    details TEXT
);

CREATE TABLE drug_group (
    group_id SERIAL PRIMARY KEY,
    group_name VARCHAR(100) NOT NULL,
    requires_prescription BOOLEAN NOT NULL,
    description TEXT
);

CREATE TABLE drug (
    drug_id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    group_id INT REFERENCES drug_group(group_id) ON DELETE SET NULL,
    expiration_date DATE,
    requires_prescription BOOLEAN,
    price_per_unit DECIMAL(10,2),
    quantity INT DEFAULT 0,
    manufacturer_id INT REFERENCES manufacturer(manufacturer_id) ON DELETE SET NULL
);

CREATE TABLE drug_batch (
    batch_id SERIAL PRIMARY KEY,
    drug_id INT REFERENCES drug(drug_id) ON DELETE CASCADE,
    production_date DATE,
    expiration_date DATE,
    batch_number VARCHAR(50)
);

CREATE TABLE client (
    client_id SERIAL PRIMARY KEY,
    full_name VARCHAR(150) NOT NULL,
    passport_number VARCHAR(20),
    passport_series VARCHAR(10),
    address VARCHAR(255)
);

CREATE TABLE contact_info (
    contact_id SERIAL PRIMARY KEY,
    phone VARCHAR(20),
    email VARCHAR(100),
    client_id INT REFERENCES client(client_id) ON DELETE CASCADE
);

CREATE TABLE users (
    user_id SERIAL PRIMARY KEY,
    username VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(50) NOT NULL,
    full_name VARCHAR(150),  -- Тільки для персоналу (admin, pharmacist); для клієнтів береться з client
    email VARCHAR(100),      -- Тільки для персоналу (admin, pharmacist); для клієнтів береться з contact_info
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    client_id INT REFERENCES client(client_id) ON DELETE SET NULL  -- Тільки для клієнтів (role='client')
);

CREATE TABLE prescription (
    prescription_id SERIAL PRIMARY KEY,
    prescription_number VARCHAR(50) UNIQUE,
    issue_date DATE,
    client_id INT REFERENCES client(client_id) ON DELETE CASCADE
);

CREATE TABLE prescription_detail (
    detail_id SERIAL PRIMARY KEY,
    prescription_id INT REFERENCES prescription(prescription_id) ON DELETE CASCADE,
    drug_id INT REFERENCES drug(drug_id) ON DELETE CASCADE,
    quantity INT NOT NULL
);

CREATE TABLE discount_type (
    discount_id SERIAL PRIMARY KEY,
    discount_name VARCHAR(100),
    discount_percent DECIMAL(5,2)
);

CREATE TABLE orders (
    order_id SERIAL PRIMARY KEY,
    client_id INT REFERENCES client(client_id) ON DELETE CASCADE,
    discount_id INT REFERENCES discount_type(discount_id) ON DELETE SET NULL,
    order_date DATE NOT NULL DEFAULT CURRENT_DATE,
    total_before_discount DECIMAL(10,2),
    total_after_discount DECIMAL(10,2),
    created_by_user_id INT REFERENCES users(user_id) ON DELETE SET NULL
);

CREATE TABLE order_detail (
    order_detail_id SERIAL PRIMARY KEY,
    order_id INT REFERENCES orders(order_id) ON DELETE CASCADE,
    drug_id INT REFERENCES drug(drug_id) ON DELETE CASCADE,
    prescription_id INT NULL REFERENCES prescription(prescription_id) ON DELETE SET NULL,
    quantity INT NOT NULL
);

CREATE TABLE user_sessions (
    session_id SERIAL PRIMARY KEY,
    user_id INT REFERENCES users(user_id) ON DELETE CASCADE,
    session_token VARCHAR(255) UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP NOT NULL
);

CREATE TABLE permissions (
    permission_id SERIAL PRIMARY KEY,
    permission_name VARCHAR(100) UNIQUE NOT NULL,
    permission_code VARCHAR(100) UNIQUE NOT NULL,
    description TEXT
);

CREATE TABLE role_permissions (
    role_permission_id SERIAL PRIMARY KEY,
    role_code VARCHAR(50) NOT NULL,
    permission_id INT REFERENCES permissions(permission_id) ON DELETE CASCADE,
    UNIQUE(role_code, permission_id)
);

