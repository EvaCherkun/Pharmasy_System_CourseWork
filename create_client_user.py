# create_client_user.py - Script to help create client users with proper linking
from werkzeug.security import generate_password_hash

print("=" * 80)
print("HOW CLIENT CREDENTIALS WORK")
print("=" * 80)
print()
print("For a client to log in and see their own orders:")
print("1. A record must exist in the 'client' table")
print("2. A user account must be created in the 'users' table")
print("3. The user's 'client_id' must link to the client record")
print()
print("=" * 80)
print()

# Example: Creating a new client user
print("EXAMPLE: Creating a new client user")
print("-" * 80)
print()

# Step 1: Create the client record
client_name = "John Doe"
passport_number = "123456789"
passport_series = "AB"
address = "123 Main Street, Kyiv"

print("STEP 1: Create the client record in the 'client' table")
print("SQL:")
print(f"INSERT INTO client (full_name, passport_number, passport_series, address)")
print(f"VALUES ('{client_name}', '{passport_number}', '{passport_series}', '{address}')")
print(f"RETURNING client_id;")
print()
print("(Note: Save the returned client_id for step 2)")
print()
print("-" * 80)
print()

# Step 2: Create the user account linked to that client
username = "johndoe"
password = "client123"
email = "john.doe@example.com"
client_id_placeholder = "<CLIENT_ID_FROM_STEP_1>"

password_hash = generate_password_hash(password)

print("STEP 2: Create the user account linked to the client")
print("SQL:")
print(f"INSERT INTO users (username, password_hash, role, full_name, email, client_id)")
print(f"VALUES (")
print(f"    '{username}',")
print(f"    '{password_hash}',")
print(f"    'client',")
print(f"    '{client_name}',")
print(f"    '{email}',")
print(f"    {client_id_placeholder}  -- Use the client_id from Step 1")
print(f");")
print()
print("-" * 80)
print()

# Alternative: One-step process using subquery
print("ALTERNATIVE: One-step process (if client already exists)")
print("SQL:")
print(f"INSERT INTO users (username, password_hash, role, full_name, email, client_id)")
print(f"SELECT")
print(f"    '{username}',")
print(f"    '{password_hash}',")
print(f"    'client',")
print(f"    '{client_name}',")
print(f"    '{email}',")
print(f"    client_id")
print(f"FROM client")
print(f"WHERE full_name = '{client_name}'")
print(f"LIMIT 1;")
print()
print("=" * 80)
print()

# Show existing test client
print("EXISTING TEST CLIENT (from earlier setup):")
print("-" * 80)
print("Username: client1")
print("Password: client123")
print("This user is linked to client record with full_name = 'Test Client'")
print()
print("=" * 80)
print()

# Generate SQL for multiple example clients
print("EXAMPLE: Creating multiple client users")
print("-" * 80)
print()

clients = [
    {
        'client_name': 'Alice Smith',
        'username': 'alice',
        'password': 'alice123',
        'email': 'alice@example.com',
        'passport_number': '987654321',
        'passport_series': 'CD',
        'address': '456 Oak Avenue, Kyiv'
    },
    {
        'client_name': 'Bob Johnson',
        'username': 'bob',
        'password': 'bob123',
        'email': 'bob@example.com',
        'passport_number': '555666777',
        'passport_series': 'EF',
        'address': '789 Pine Street, Kyiv'
    }
]

for i, client in enumerate(clients, 1):
    print(f"--- Client {i}: {client['client_name']} ---")
    password_hash = generate_password_hash(client['password'])
    
    print("-- Step 1: Create client record")
    print(f"INSERT INTO client (full_name, passport_number, passport_series, address)")
    print(f"VALUES ('{client['client_name']}', '{client['passport_number']}', '{client['passport_series']}', '{client['address']}')")
    print(f"RETURNING client_id;")
    print()
    
    print("-- Step 2: Create user account (use client_id from Step 1)")
    print("-- Note: full_name and email are NULL for clients (taken from client/contact_info tables)")
    print(f"INSERT INTO users (username, password_hash, role, full_name, email, client_id)")
    print(f"SELECT")
    print(f"    '{client['username']}',")
    print(f"    '{password_hash}',")
    print(f"    'client',")
    print(f"    NULL,  -- full_name береться з client")
    print(f"    NULL,  -- email береться з contact_info")
    print(f"    client_id")
    print(f"FROM client")
    print(f"WHERE full_name = '{client['client_name']}'")
    print(f"LIMIT 1;")
    print()
    print(f"Login credentials:")
    print(f"  Username: {client['username']}")
    print(f"  Password: {client['password']}")
    print()
    print("-" * 80)
    print()

print("=" * 80)
print("VERIFICATION QUERIES")
print("=" * 80)
print()
print("To verify a client user is properly linked:")
print()
print("-- Check if user has client_id:")
print("SELECT user_id, username, role, client_id, full_name")
print("FROM users")
print("WHERE role = 'client';")
print()
print("-- Check which orders a specific client can see:")
print("SELECT o.order_id, o.order_date, o.total_after_discount, c.full_name")
print("FROM orders o")
print("JOIN client c ON o.client_id = c.client_id")
print("WHERE c.client_id = 1;  -- Replace 1 with the client_id")
print()
print("=" * 80)

