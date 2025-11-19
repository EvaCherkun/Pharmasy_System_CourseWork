# generate_passwords.py - Script to generate password hashes for users
from werkzeug.security import generate_password_hash

# Define users and their passwords
users = [
    {'username': 'admin', 'password': 'admin123', 'role': 'admin', 'full_name': 'System Administrator', 'email': 'admin@pharmacy.com'},
    {'username': 'pharmacist1', 'password': 'pharm123', 'role': 'pharmacist', 'full_name': 'John Pharmacist', 'email': 'pharmacist@pharmacy.com'},
    {'username': 'client1', 'password': 'client123', 'role': 'client', 'full_name': 'Test Client', 'email': 'client@example.com'},
]

print("=" * 80)
print("PASSWORD HASHES FOR DATABASE USERS")
print("=" * 80)
print()

for user in users:
    password_hash = generate_password_hash(user['password'])
    print(f"Username: {user['username']}")
    print(f"Password: {user['password']}")
    print(f"Role: {user['role']}")
    print(f"Full Name: {user['full_name']}")
    print(f"Email: {user['email']}")
    print(f"Password Hash: {password_hash}")
    print()
    print("-" * 80)
    print()

print("=" * 80)
print("SQL INSERT STATEMENTS")
print("=" * 80)
print()

# Generate SQL INSERT statements
print("-- First, create a test client if not exists")
print("INSERT INTO client (full_name, passport_number, passport_series, address)")
print("VALUES ('Test Client', '123456789', 'AB', 'Test Address')")
print("ON CONFLICT DO NOTHING;")
print()

print("-- Insert users")
for user in users:
    if user['role'] == 'client':
        # For client users, we need to get the client_id
        # Note: full_name and email are NULL for clients (taken from client/contact_info tables)
        password_hash = generate_password_hash(user['password'])
        print(f"-- User: {user['username']}")
        print(f"INSERT INTO users (username, password_hash, role, full_name, email, client_id)")
        print(f"SELECT '{user['username']}', '{password_hash}', '{user['role']}', NULL, NULL, client_id")
        print(f"FROM client WHERE full_name = 'Test Client' LIMIT 1;")
    else:
        # For staff users, client_id is NULL
        password_hash = generate_password_hash(user['password'])
        print(f"-- User: {user['username']}")
        print(f"INSERT INTO users (username, password_hash, role, full_name, email, client_id)")
        print(f"VALUES ('{user['username']}', '{password_hash}', '{user['role']}', '{user['full_name']}', '{user['email']}', NULL);")
    print()

print("=" * 80)
print("Done! Copy the SQL statements above and run them in your PostgreSQL database.")
print("=" * 80)

