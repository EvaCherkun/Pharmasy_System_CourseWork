# decorators.py - Permission and role-based access control decorators
from functools import wraps
from flask import redirect, url_for, flash, session
from auth import get_current_user

def login_required(f):
    """Decorator to require user to be logged in"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        user = get_current_user()
        if not user:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def role_required(*roles):
    """Decorator to require user to have one of the specified roles"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            user = get_current_user()
            if not user:
                flash('Please log in to access this page.', 'warning')
                return redirect(url_for('login'))
            if user['role'] not in roles:
                flash('You do not have permission to access this page.', 'danger')
                return redirect(url_for('home'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def permission_required(permission_code):
    """Decorator to require user to have a specific permission"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            user = get_current_user()
            if not user:
                flash('Please log in to access this page.', 'warning')
                return redirect(url_for('login'))
            
            # Check if user has the permission
            if permission_code not in user.get('permissions', []):
                flash('You do not have permission to perform this action.', 'danger')
                return redirect(url_for('home'))
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def client_own_data_required(f):
    """Decorator to ensure clients can only access their own data"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        user = get_current_user()
        if not user:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('login'))
        
        # If user is a client, ensure they can only access their own data
        if user['role'] == 'client':
            # Check if accessing own data (client_id should match)
            if 'client_id' in kwargs:
                if user.get('client_id') != kwargs['client_id']:
                    flash('You can only access your own data.', 'danger')
                    return redirect(url_for('home'))
        
        return f(*args, **kwargs)
    return decorated_function

