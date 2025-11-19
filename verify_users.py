# verify_users.py - Script to verify users in database and test login
from database_connection import get_connection
from werkzeug.security import check_password_hash

def verify_user_in_database(username):
    """Check if user exists and show their details"""
    conn = get_connection()
    cur = conn.cursor()
    
    try:
        cur.execute("""
            SELECT user_id, username, role, full_name, email, client_id, is_active
            FROM users
            WHERE username = %s
        """, (username,))
        
        user = cur.fetchone()
        
        if user:
            user_id, username_db, role, full_name, email, client_id, is_active = user
            print(f"[OK] User found:")
            print(f"  User ID: {user_id}")
            print(f"  Username: {username_db}")
            print(f"  Role: {role}")
            print(f"  Full Name: {full_name}")
            print(f"  Email: {email}")
            print(f"  Client ID: {client_id}")
            print(f"  Is Active: {is_active}")
            
            if role == 'client' and client_id:
                # Check if client exists
                cur.execute("SELECT client_id, full_name FROM client WHERE client_id = %s", (client_id,))
                client = cur.fetchone()
                if client:
                    print(f"  [OK] Linked to client: {client[1]} (ID: {client[0]})")
                else:
                    print(f"  [WARNING] client_id {client_id} not found in client table!")
            elif role == 'client' and not client_id:
                print(f"  [WARNING] Client user has no client_id! They won't be able to see orders.")
            
            return True
        else:
            print(f"[NOT FOUND] User '{username}' NOT FOUND in database")
            return False
            
    except Exception as e:
        print(f"Error: {e}")
        return False
    finally:
        conn.close()

def list_all_users():
    """List all users in the database"""
    conn = get_connection()
    cur = conn.cursor()
    
    try:
        cur.execute("""
            SELECT user_id, username, role, full_name, email, client_id, is_active
            FROM users
            ORDER BY role, username
        """)
        
        users = cur.fetchall()
        
        print("=" * 80)
        print("ALL USERS IN DATABASE")
        print("=" * 80)
        print()
        
        if users:
            for user in users:
                user_id, username, role, full_name, email, client_id, is_active = user
                status = "[Active]" if is_active else "[Inactive]"
                client_info = f"Client ID: {client_id}" if client_id else "No client_id"
                print(f"{status:10} | {role:12} | {username:15} | {full_name:30} | {client_info}")
        else:
            print("No users found in database!")
        
        print()
        print("=" * 80)
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        conn.close()

def test_password(username, password):
    """Test if a password works for a username"""
    conn = get_connection()
    cur = conn.cursor()
    
    try:
        cur.execute("""
            SELECT password_hash, is_active
            FROM users
            WHERE username = %s
        """, (username,))
        
        result = cur.fetchone()
        
        if not result:
            print(f"[ERROR] Username '{username}' not found")
            return False
        
        password_hash, is_active = result
        
        if not is_active:
            print(f"[ERROR] Account is inactive")
            return False
        
        if check_password_hash(password_hash, password):
            print(f"[OK] Password is CORRECT for '{username}'")
            return True
        else:
            print(f"[ERROR] Password is INCORRECT for '{username}'")
            return False
            
    except Exception as e:
        print(f"Error: {e}")
        return False
    finally:
        conn.close()

if __name__ == "__main__":
    print("=" * 80)
    print("USER VERIFICATION TOOL")
    print("=" * 80)
    print()
    
    # List all users
    list_all_users()
    print()
    
    # Test specific users
    print("Testing specific users:")
    print("-" * 80)
    
    test_users = ['admin', 'pharmacist1', 'client1', 'alice', 'bob']
    
    for username in test_users:
        print(f"\nChecking: {username}")
        verify_user_in_database(username)
        print()

