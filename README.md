# Pharmacy Information System

A comprehensive Flask-based pharmacy management system with PostgreSQL database, authentication, role-based access control, and reporting capabilities.

## Features Implemented

### ✅ Phase 1: Database Schema
- Complete database schema with all required tables
- Indexes for performance optimization
- Foreign key constraints and data integrity
- Users table with unified authentication (staff and clients)
- Access rights system (permissions and role_permissions tables)

### ✅ Phase 2: Authentication & Authorization
- User login/logout functionality
- Session management
- Role-based access control (admin, pharmacist, client)
- Permission-based route protection
- Password hashing with bcrypt

**Files:**
- `auth.py` - Authentication functions
- `decorators.py` - Permission and role decorators
- `templates/login.html` - Login page
- `templates/dashboard.html` - User dashboard

### ✅ Phase 3: Stored Procedures, Functions & Triggers
- Database functions for discount calculation
- Prescription validation functions
- Drug availability checking
- Stored procedures for order creation
- Triggers for automatic quantity updates
- Triggers for expired drug prevention
- Triggers for stock availability checking
- Triggers for prescription requirement validation

**Files:**
- `functions.sql` - Database functions
- `procedures.sql` - Stored procedures
- `triggers.sql` - Database triggers

### ✅ Phase 5: Required Queries
All 6 required queries implemented:

1. **Drug group with largest quantity** - `/reports/query1`
2. **Average order cost per client (last 6 months)** - `/reports/query2`
3. **Most expensive order date for each client** - `/reports/query3`
4. **TOP 15 most frequently purchased drugs** - `/reports/query4`
5. **Orders from previous week by drug group** - `/reports/query5`
6. **Top clients by orders and total amount** - `/reports/query6`

**Files:**
- `queries.py` - All query functions
- `templates/reports.html` - Reports dashboard
- `templates/query_results.html` - Generic results template
- `templates/query5_form.html` - Query 5 form
- `templates/query6_results.html` - Query 6 results

### 🔄 Phase 4: CRUD Operations
Basic CRUD module created with functions for:
- Drugs (create, read, update, delete)
- Clients (create, read, update, delete)
- Manufacturers (read)
- Drug Groups (read)

**Files:**
- `crud.py` - CRUD operations module

**Note:** Full CRUD UI templates and routes can be added as needed. The foundation is in place.

## Installation

1. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up PostgreSQL database:**

   **Important:** Execute scripts in this exact order!
   
   ```bash
   # 1. Create database structure (tables only)
   psql -d pharmacy_system -f schema.sql
   
   # 2. Create indexes for performance optimization
   psql -d pharmacy_system -f indexes.sql
   
   # 3. Grant permissions to pharmacy_user
   psql -d pharmacy_system -f permissions.sql
   
   # 4. Insert initial data (includes test users and prescriptions)
   psql -d pharmacy_system -f insert.sql
   
   # 5. Create functions
   psql -d pharmacy_system -f functions.sql
   
   # 6. Create procedures
   psql -d pharmacy_system -f procedures.sql
   
   # 7. Create triggers
   psql -d pharmacy_system -f triggers.sql
   ```
   
   **SQL Files:**
   - `schema.sql` - Create tables only (11 tables with foreign keys)
   - `indexes.sql` - Create indexes (50+ indexes for performance optimization)
   - `permissions.sql` - Grant privileges to `pharmacy_user` for database operations
   - `insert.sql` - Initial data: 8 drug groups, 8 manufacturers, 100+ drugs, test users (alice, bob), test prescriptions
   - `functions.sql` - 4 functions: discount calculation, prescription validation, drug availability check, discount type retrieval
   - `procedures.sql` - 2 procedures: order creation with validation, drug quantity update
   - `triggers.sql` - 5 triggers: expired drug check, stock availability check, prescription requirement check, automatic quantity update, discount calculation

3. **Configure database connection:**
   - Update `database_connection.py` with your PostgreSQL credentials

4. **Run the application:**
   ```bash
   python app.py
   ```

5. **Access the application:**
   - Open browser to `http://localhost:5000`
   - **Test credentials** (created automatically in `insert.sql`):
     - **Alice Smith:** username `alice`, password `alice123`
     - **Bob Johnson:** username `bob`, password `bob123`

## User Roles

- **Admin**: Full access to all features
- **Pharmacist**: Can manage drugs, create orders, view reports
- **Client**: Can view own orders and prescriptions

## Client vs User Logic

**Important:** `client` and `users` are **different entities**, though they can be linked!

### Key Concepts

1. **CLIENT** = A person who buys medicines (may or may not have a user account)
2. **USER** = A login account for accessing the system
3. **STAFF** (admin, pharmacist) = Employees who are NOT clients (they don't buy medicines)

### User Types

#### 1. Staff Users (admin, pharmacist)
- ❌ **NOT clients** (they don't buy medicines - they are employees)
- ❌ **NO record** in `client` table (because they don't buy medicines)
- ✅ Have account in `users` with `role = 'admin'` or `role = 'pharmacist'`
- ✅ `client_id = NULL` in `users` (not linked to any client)
- ✅ `full_name` and `email` stored **directly in `users`** (no link to client)
- ✅ **CAN create orders** for clients (they work in the pharmacy)

#### 2. Client-Users (role='client')
- ✅ **ARE clients** (they buy medicines)
- ✅ **HAVE record** in `client` table (because they buy medicines)
- ✅ Have account in `users` with `role = 'client'`
- ✅ `client_id` points to record in `client`
- ✅ `full_name = NULL` and `email = NULL` in `users` (to avoid duplication)
- ✅ `full_name` and `email` are retrieved from `client` and `contact_info` via JOIN
- ✅ **CAN create orders** themselves (after login)

#### 3. Client Without User Account
- ✅ **IS a client** (has record in `client` - they buy medicines)
- ❌ **NO account** in `users` (cannot log in)
- ❌ **CANNOT create orders** themselves (login required)
- ✅ Staff can create orders for such clients (staff logs in and creates order for them)

### Important Distinction

**Client without user account** vs **Staff (admin/pharmacist)**:

| Aspect | Client Without Account | Staff (Admin/Pharmacist) |
|--------|----------------------|------------------------|
| **Buys medicines?** | ✅ YES (is a client) | ❌ NO (is an employee) |
| **Has record in `client`?** | ✅ YES | ❌ NO |
| **Has account in `users`?** | ❌ NO | ✅ YES |
| **Can log in?** | ❌ NO | ✅ YES |
| **Can create orders?** | ❌ NO (needs staff help) | ✅ YES (for clients) |
| **Purpose** | Customer who buys medicines | Employee who works in pharmacy |

**Example:**
- **Client without account:** Grandma comes to pharmacy, staff creates order for her. She has record in `client`, but no login.
- **Staff (admin):** Pharmacist works in pharmacy, has login account, creates orders for clients. No record in `client` because they don't buy medicines.

### Order Creation Logic

**Important:** Orders can be created **ONLY after login**!

#### Scenario 1: Client-User Creates Order Themselves
1. Client logs in (has account in `users` with `role='client'`)
2. Adds drugs to cart
3. Checks out through cart
4. System creates order with `client_id` from user session
5. `created_by_user_id` = client-user's ID

#### Scenario 2: Staff Creates Order for Client
1. Staff (admin/pharmacist) logs in
2. Fills form with client data (name, passport)
3. System checks if client exists:
   - If **EXISTS** - uses existing `client_id`
   - If **NOT EXISTS** - automatically creates new record in `client`
4. Creates order with client's `client_id`
5. `created_by_user_id` = staff member's ID (who created it)

### Data Storage Strategy

- **For Staff:** `full_name` and `email` in `users` (no client record exists)
- **For Client-Users:** `full_name` and `email` are `NULL` in `users`, retrieved from `client` and `contact_info` via `COALESCE()` in queries
- **Result:** No data duplication, single source of truth for client information

### Implementation

The `auth.py` login function uses `COALESCE()` to automatically select the correct data source:
```sql
COALESCE(u.full_name, c.full_name) as full_name
COALESCE(u.email, ci.email) as email
```

This ensures:
- Staff get their data from `users` table
- Client-users get their data from `client` and `contact_info` tables

## Database Structure

### Key Tables
- `users` - System users (staff and clients with login accounts)
- `client` - Customer information (all clients, with or without user accounts)
- `contact_info` - Client contact information (phone, email)
- `drug` - Drug inventory
- `drug_group` - Drug categories
- `manufacturer` - Drug manufacturers
- `orders` - Sales orders (created only after login)
- `order_detail` - Order line items
- `prescription` - Prescriptions
- `permissions` - System permissions
- `role_permissions` - Role-permission mappings
- `user_sessions` - Active user sessions

## API Routes

### Authentication
- `GET/POST /login` - User login
- `GET /logout` - User logout
- `GET /dashboard` - User dashboard

### Main Features
- `GET /drugs` - View available drugs
- `GET/POST /orders` - Create and view orders
- `GET /reports` - Reports dashboard

### Reports
- `GET /reports/query1` - Drug group with largest quantity
- `GET /reports/query2` - Average order cost per client
- `GET /reports/query3` - Most expensive order date
- `GET /reports/query4` - TOP 15 most purchased drugs
- `GET/POST /reports/query5` - Orders from previous week
- `GET /reports/query6` - Top clients analysis

## Security Features

- Password hashing with bcrypt
- Session-based authentication
- Role-based access control
- Permission-based route protection
- SQL injection prevention (parameterized queries)
- Input validation

## Business Rules Enforced

- Cannot sell expired drugs (database trigger)
- Cannot sell out-of-stock drugs (database trigger)
- Prescription-only drugs require valid prescription (database trigger)
- Automatic quantity updates on order (database trigger)
- 10% discount if order date day matches passport number (database function)

## Next Steps

To complete the full implementation:

1. **Add CRUD UI templates** for all entities
2. **Create user management interface** (admin only)
3. **Add more comprehensive error handling**
4. **Implement data export** (CSV/PDF) for reports
5. **Add pagination** for large result sets
6. **Create deployment documentation**

## Notes

- Database connection user is set to `pharmacy_admin` in `database_connection.py`
- Test users and prescriptions are created automatically when running `insert.sql`
- All SQL scripts should be run in order: schema → indexes → permissions → insert → functions → procedures → triggers
- All additional SQL scripts have been merged into main files for convenience

