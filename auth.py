# auth.py - Authentication and session management
from werkzeug.security import generate_password_hash, check_password_hash
from database_connection import get_connection
from flask import session

def hash_password(password):
    """Hash a password using werkzeug's pbkdf2"""
    return generate_password_hash(password)

def verify_password(password, password_hash):
    """Verify a password against its hash"""
    try:
        return check_password_hash(password_hash, password)
    except Exception:
        return False

def login_user(username, password):
    """
    Authenticate a user and return user info if successful.
    Returns: (success: bool, user_data: dict or None, message: str)
    """
    conn = get_connection()
    cur = conn.cursor()
    
    try:
        # Get user from database with client info if available
        # For clients, get full_name and email from client/contact_info tables
        # For staff (admin, pharmacist), get from users table
        cur.execute("""
            SELECT 
                u.user_id, 
                u.username, 
                u.password_hash, 
                u.role, 
                COALESCE(u.full_name, c.full_name) as full_name,
                COALESCE(u.email, ci.email) as email,
                u.client_id, 
                u.is_active
            FROM users u
            LEFT JOIN client c ON u.client_id = c.client_id
            LEFT JOIN contact_info ci ON u.client_id = ci.client_id
            WHERE u.username = %s
        """, (username,))
        
        user = cur.fetchone()
        
        if not user:
            conn.close()
            return False, None, "Invalid username or password"
        
        user_id, username_db, password_hash, role, full_name, email, client_id, is_active = user
        
        if not is_active:
            conn.close()
            return False, None, "Account is inactive. Please contact administrator."
        
        # Verify password
        if not verify_password(password, password_hash):
            conn.close()
            return False, None, "Invalid username or password"
        
        # Get user permissions
        cur.execute("""
            SELECT permission_code
            FROM role_permissions rp
            JOIN permissions p ON rp.permission_id = p.permission_id
            WHERE rp.role_code = %s
        """, (role,))
        
        permissions = [row[0] for row in cur.fetchall()]
        
        user_data = {
            'user_id': user_id,
            'username': username_db,
            'role': role,
            'full_name': full_name,
            'email': email,
            'client_id': client_id,
            'permissions': permissions
        }
        
        conn.close()
        return True, user_data, "Login successful"
        
    except Exception as e:
        conn.close()
        return False, None, f"Error during login: {str(e)}"

def logout_user():
    """Clear user session"""
    session.clear()

def get_current_user():
    """Get current logged-in user from session"""
    if 'user_id' in session:
        return {
            'user_id': session.get('user_id'),
            'username': session.get('username'),
            'role': session.get('role'),
            'full_name': session.get('full_name'),
            'email': session.get('email'),
            'client_id': session.get('client_id'),
            'permissions': session.get('permissions', [])
        }
    return None

def is_logged_in():
    """Check if user is logged in"""
    return 'user_id' in session

def require_login():
    """Check if user is logged in, return user or None"""
    return get_current_user()

