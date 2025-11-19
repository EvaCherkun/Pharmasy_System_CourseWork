from flask import Flask, render_template, request, redirect, url_for, flash, session
from queries import (
    get_available_drugs, get_orders, create_order, create_order_for_client, create_order_for_client_with_items, get_all_drug_groups,
    get_drug_group_largest_quantity, get_average_order_cost_per_client,
    get_most_expensive_order_date_per_client, get_top_15_most_purchased_drugs,
    get_orders_previous_week_by_group, get_top_clients_by_orders_and_amount
)
from crud import (
    get_all_drugs, get_drug_by_id, create_drug, update_drug, delete_drug,
    get_all_clients, get_client_by_id, create_client, update_client, delete_client,
    get_all_manufacturers, get_all_drug_groups_crud
)
from prescription_crud import (
    get_all_prescriptions, get_prescription_by_id, get_prescription_details,
    create_prescription, add_drug_to_prescription, delete_prescription
)
from auth import login_user, logout_user, get_current_user, is_logged_in
from decorators import login_required, role_required, permission_required

app = Flask(__name__)
app.secret_key = "pharmacy_secret"

@app.route('/')
def home():
    user = get_current_user()
    return render_template('base.html', user=user)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if not username or not password:
            flash('Please enter both username and password.', 'danger')
            return render_template('login.html')
        
        success, user_data, message = login_user(username, password)
        
        if success:
            # Store user info in session
            session['user_id'] = user_data['user_id']
            session['username'] = user_data['username']
            session['role'] = user_data['role']
            session['full_name'] = user_data['full_name']
            session['email'] = user_data.get('email')
            session['client_id'] = user_data.get('client_id')
            session['permissions'] = user_data['permissions']
            
            flash(message, 'success')
            return redirect(url_for('dashboard'))
        else:
            flash(message, 'danger')
            return render_template('login.html')
    
    # GET request - show login form
    if is_logged_in():
        return redirect(url_for('dashboard'))
    return render_template('login.html')

@app.route('/logout')
def logout():
    logout_user()
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    user = get_current_user()
    return render_template('dashboard.html', user=user)

@app.route('/drugs')
@login_required
@permission_required('drug:read')
def drugs():
    drugs_list = get_all_drugs()  # Full drug details for CRUD
    return render_template('drugs.html', drugs=drugs_list, user=get_current_user())

@app.route('/drugs/create', methods=['GET', 'POST'])
@login_required
@permission_required('drug:create')
def drug_create():
    if request.method == 'POST':
        name = request.form.get('name')
        group_id = request.form.get('group_id')
        manufacturer_id = request.form.get('manufacturer_id') or None
        expiration_date = request.form.get('expiration_date') or None
        requires_prescription = request.form.get('requires_prescription') == 'on'
        price_per_unit = request.form.get('price_per_unit')
        quantity = request.form.get('quantity')
        
        try:
            group_id = int(group_id) if group_id else None
            manufacturer_id = int(manufacturer_id) if manufacturer_id else None
            price_per_unit = float(price_per_unit) if price_per_unit else None
            quantity = int(quantity) if quantity else 0
        except ValueError:
            flash('Invalid input values.', 'danger')
            return redirect(url_for('drug_create'))
        
        success, drug_id, message = create_drug(name, group_id, manufacturer_id, expiration_date, 
                                               requires_prescription, price_per_unit, quantity)
        flash(message, 'success' if success else 'danger')
        return redirect(url_for('drugs'))
    
    groups = get_all_drug_groups_crud()
    manufacturers = get_all_manufacturers()
    return render_template('drug_form.html', drug=None, groups=groups, manufacturers=manufacturers, 
                          user=get_current_user(), action='Create')

@app.route('/drugs/<int:drug_id>/edit', methods=['GET', 'POST'])
@login_required
@permission_required('drug:update')
def drug_edit(drug_id):
    if request.method == 'POST':
        name = request.form.get('name')
        group_id = request.form.get('group_id')
        manufacturer_id = request.form.get('manufacturer_id') or None
        expiration_date = request.form.get('expiration_date') or None
        requires_prescription = request.form.get('requires_prescription') == 'on'
        price_per_unit = request.form.get('price_per_unit')
        quantity = request.form.get('quantity')
        
        try:
            group_id = int(group_id) if group_id else None
            manufacturer_id = int(manufacturer_id) if manufacturer_id else None
            price_per_unit = float(price_per_unit) if price_per_unit else None
            quantity = int(quantity) if quantity else 0
        except ValueError:
            flash('Invalid input values.', 'danger')
            return redirect(url_for('drug_edit', drug_id=drug_id))
        
        success, message = update_drug(drug_id, name, group_id, manufacturer_id, expiration_date,
                                      requires_prescription, price_per_unit, quantity)
        flash(message, 'success' if success else 'danger')
        return redirect(url_for('drugs'))
    
    drug = get_drug_by_id(drug_id)
    if not drug:
        flash('Drug not found.', 'danger')
        return redirect(url_for('drugs'))
    
    groups = get_all_drug_groups_crud()
    manufacturers = get_all_manufacturers()
    return render_template('drug_form.html', drug=drug, groups=groups, manufacturers=manufacturers,
                          user=get_current_user(), action='Edit')

@app.route('/drugs/<int:drug_id>/delete', methods=['POST'])
@login_required
@permission_required('drug:delete')
def drug_delete(drug_id):
    success, message = delete_drug(drug_id)
    flash(message, 'success' if success else 'danger')
    return redirect(url_for('drugs'))

@app.route('/cart/add', methods=['POST'])
@login_required
def add_to_cart():
    user = get_current_user()
    
    drug_id = request.form.get('drug_id')
    quantity = request.form.get('quantity')
    prescription_number = request.form.get('prescription_number') or None

    if not (drug_id and quantity):
        flash('Please fill in all required fields.', 'danger')
        return redirect(url_for('orders'))

    try:
        drug_id = int(drug_id)
        quantity = int(quantity)
    except ValueError:
        flash('Invalid drug or quantity.', 'danger')
        return redirect(url_for('orders'))

    # Initialize cart if it doesn't exist
    if 'cart' not in session:
        session['cart'] = []

    # Always add as a new item (allow multiple entries of the same drug)
    cart = session.get('cart', [])
    cart.append({
        'drug_id': drug_id,
        'quantity': quantity,
        'prescription_number': prescription_number
    })
    session['cart'] = cart
    session.modified = True  # Ensure session is saved
    flash('Item added to cart.', 'success')
    return redirect(url_for('orders'))

@app.route('/cart/remove/<int:index>', methods=['POST'])
@login_required
def remove_from_cart(index):
    user = get_current_user()
    
    cart = session.get('cart', [])
    if 0 <= index < len(cart):
        removed_item = cart.pop(index)
        session['cart'] = cart
        session.modified = True  # Ensure session is saved
        flash('Item removed from cart.', 'success')
    else:
        flash('Invalid item index.', 'danger')
    return redirect(url_for('orders'))

@app.route('/cart/checkout', methods=['POST'])
@login_required
def checkout_cart():
    user = get_current_user()
    
    cart = session.get('cart', [])
    if not cart:
        flash('Cart is empty.', 'danger')
        return redirect(url_for('orders'))
    
    # For clients, use their client_id from session
    if user['role'] == 'client':
        if not user.get('client_id'):
            flash('Client account not properly linked.', 'danger')
            return redirect(url_for('dashboard'))
        
        client_id = user['client_id']
    else:
        # For staff, get client_id from form
        client_id = request.form.get('client_id')
        if not client_id:
            flash('Please select a client.', 'danger')
            return redirect(url_for('orders'))
        
        try:
            client_id = int(client_id)
        except (ValueError, TypeError):
            flash('Invalid client ID.', 'danger')
            return redirect(url_for('orders'))
    
    # Debug: log the checkout attempt
    print(f"Checkout attempt: user_id={user['user_id']}, role={user['role']}, client_id={client_id}, cart_items={len(cart)}")
    
    success, message = create_order_for_client_with_items(
        client_id=client_id,
        cart_items=cart,
        created_by_user_id=user['user_id']
    )
    
    if success:
        session['cart'] = []  # Clear cart after successful checkout
        session['selected_client_id'] = None  # Clear selected client
        session.modified = True  # Ensure session is saved
        flash(message, 'success')
    else:
        flash(message, 'danger')
    
    return redirect(url_for('orders'))

@app.route('/orders', methods=['GET', 'POST'])
@login_required
def orders():
    user = get_current_user()
    
    # Check permissions
    if user['role'] == 'client':
        # Clients can only view their own orders
        if not user.get('client_id'):
            flash('Client account not properly linked.', 'danger')
            return redirect(url_for('dashboard'))
    elif 'order:create' not in user.get('permissions', []):
        # Staff need order:create permission to access orders
        flash('You do not have permission to access orders.', 'danger')
        return redirect(url_for('dashboard'))
    
    # POST requests are now handled by cart routes (add_to_cart, checkout_cart)
    # Old single-item order creation for staff has been replaced with cart functionality

    # GET - Show orders
    # If client, only show their orders; if staff, show all orders
    client_id = user.get('client_id') if user['role'] == 'client' else None
    orders_list = get_orders(client_id=client_id)
    drugs_list = get_available_drugs()  # Clients can also see available drugs to order
    # Clients can create orders for themselves, staff can create orders for any client
    can_create = (user['role'] == 'client') or ('order:create' in user.get('permissions', []))
    
    # Get clients list for staff
    clients_list = []
    if user['role'] != 'client' and can_create:
        from crud import get_all_clients
        clients_list = get_all_clients()
    
    # Get cart items with drug details for all users
    cart_items = []
    if 'cart' in session:
        cart = session.get('cart', [])
        for item in cart:
            drug_id = item['drug_id']
            # Get drug details
            for drug in drugs_list:
                if drug[0] == drug_id:  # drug[0] is drug_id
                    cart_items.append({
                        'drug_id': drug_id,
                        'name': drug[1],  # drug[1] is name
                        'quantity': item['quantity'],
                        'price': drug[3],  # drug[3] is price_per_unit
                        'available': drug[2],  # drug[2] is quantity
                        'prescription_number': item.get('prescription_number')
                    })
                    break
    
    return render_template('orders.html', orders=orders_list, drugs=drugs_list, 
                         user=user, can_create=can_create, cart_items=cart_items,
                         clients=clients_list)

@app.route('/reports')
@login_required
@permission_required('report:view_all')
def reports():
    """Reports dashboard"""
    return render_template('reports.html', user=get_current_user())

@app.route('/reports/query1')
@login_required
@permission_required('report:view_all')
def report_query1():
    """Query 1: Drug group with largest quantity"""
    result = get_drug_group_largest_quantity()
    return render_template('query_results.html', 
                         query_name="Drug Group with Largest Quantity",
                         result=result,
                         columns=['Group Name', 'Total Quantity'],
                         user=get_current_user())

@app.route('/reports/query2')
@login_required
@permission_required('report:view_all')
def report_query2():
    """Query 2: Average order cost per client (last 6 months)"""
    results = get_average_order_cost_per_client()
    return render_template('query_results.html',
                         query_name="Average Order Cost per Client (Last 6 Months)",
                         result=results,
                         columns=['Client ID', 'Client Name', 'Average Order Cost'],
                         user=get_current_user())

@app.route('/reports/query3')
@login_required
@permission_required('report:view_all')
def report_query3():
    """Query 3: Most expensive order date for each client"""
    results = get_most_expensive_order_date_per_client()
    return render_template('query_results.html',
                         query_name="Most Expensive Order Date per Client",
                         result=results,
                         columns=['Client ID', 'Client Name', 'Order Date', 'Total Amount'],
                         user=get_current_user())

@app.route('/reports/query4')
@login_required
@permission_required('report:view_all')
def report_query4():
    """Query 4: TOP 15 most frequently purchased drugs"""
    results = get_top_15_most_purchased_drugs()
    return render_template('query_results.html',
                         query_name="TOP 15 Most Frequently Purchased Drugs",
                         result=results,
                         columns=['Drug ID', 'Drug Name', 'Purchase Count', 'Total Quantity'],
                         user=get_current_user())

@app.route('/reports/query5', methods=['GET', 'POST'])
@login_required
@permission_required('report:view_all')
def report_query5():
    """Query 5: Orders from previous week by drug group"""
    groups = get_all_drug_groups()
    
    if request.method == 'POST':
        group_id = request.form.get('group_id')
        if group_id:
            try:
                group_id = int(group_id)
                results = get_orders_previous_week_by_group(group_id)
                selected_group = next((g[1] for g in groups if g[0] == group_id), 'Unknown')
                return render_template('query_results.html',
                                     query_name=f"Orders from Previous Week - {selected_group}",
                                     result=results,
                                     columns=['Order ID', 'Order Date', 'Client Name', 'Drug Name', 'Quantity', 'Total Amount'],
                                     user=get_current_user())
            except ValueError:
                flash('Invalid group ID', 'danger')
    
    return render_template('query5_form.html', groups=groups, user=get_current_user())

@app.route('/reports/query6')
@login_required
@permission_required('report:view_all')
def report_query6():
    """Query 6: Top clients by orders and total amount"""
    most_orders, highest_total = get_top_clients_by_orders_and_amount()
    return render_template('query6_results.html',
                         query_name="Top Clients Analysis",
                         most_orders=most_orders,
                         highest_total=highest_total,
                         user=get_current_user())

# ====== CLIENT CRUD ROUTES ======
@app.route('/clients')
@login_required
@permission_required('client:read')
def clients():
    clients_list = get_all_clients()
    return render_template('clients.html', clients=clients_list, user=get_current_user())

@app.route('/clients/create', methods=['GET', 'POST'])
@login_required
@permission_required('client:create')
def client_create():
    if request.method == 'POST':
        full_name = request.form.get('full_name')
        passport_number = request.form.get('passport_number') or None
        passport_series = request.form.get('passport_series') or None
        address = request.form.get('address') or None
        
        success, client_id, message = create_client(full_name, passport_number, passport_series, address)
        flash(message, 'success' if success else 'danger')
        return redirect(url_for('clients'))
    
    return render_template('client_form.html', client=None, user=get_current_user(), action='Create')

@app.route('/clients/<int:client_id>/edit', methods=['GET', 'POST'])
@login_required
@permission_required('client:update')
def client_edit(client_id):
    if request.method == 'POST':
        full_name = request.form.get('full_name')
        passport_number = request.form.get('passport_number') or None
        passport_series = request.form.get('passport_series') or None
        address = request.form.get('address') or None
        
        success, message = update_client(client_id, full_name, passport_number, passport_series, address)
        flash(message, 'success' if success else 'danger')
        return redirect(url_for('clients'))
    
    client = get_client_by_id(client_id)
    if not client:
        flash('Client not found.', 'danger')
        return redirect(url_for('clients'))
    
    return render_template('client_form.html', client=client, user=get_current_user(), action='Edit')

@app.route('/clients/<int:client_id>/delete', methods=['POST'])
@login_required
@permission_required('client:delete')
def client_delete(client_id):
    success, message = delete_client(client_id)
    flash(message, 'success' if success else 'danger')
    return redirect(url_for('clients'))

# ====== PRESCRIPTION ROUTES ======
@app.route('/prescriptions')
@login_required
def prescriptions():
    user = get_current_user()
    # Clients can only see their own prescriptions
    client_id = user.get('client_id') if user['role'] == 'client' else None
    prescriptions_list = get_all_prescriptions(client_id=client_id)
    return render_template('prescriptions.html', prescriptions=prescriptions_list, user=user)

@app.route('/prescriptions/create', methods=['GET', 'POST'])
@login_required
@role_required('admin')  # Only admin can create prescriptions (representing doctors)
def prescription_create():
    if request.method == 'POST':
        client_id = request.form.get('client_id')
        prescription_number = request.form.get('prescription_number') or None
        issue_date = request.form.get('issue_date') or None
        
        if not client_id:
            flash('Please select a client.', 'danger')
            return redirect(url_for('prescription_create'))
        
        try:
            client_id = int(client_id)
        except ValueError:
            flash('Invalid client ID.', 'danger')
            return redirect(url_for('prescription_create'))
        
        # Parse issue_date if provided
        from datetime import datetime
        if issue_date:
            try:
                issue_date = datetime.strptime(issue_date, '%Y-%m-%d').date()
            except ValueError:
                flash('Invalid date format.', 'danger')
                return redirect(url_for('prescription_create'))
        
        # Get drug items from form (if any)
        drug_items = []
        drug_ids = request.form.getlist('drug_id[]')
        quantities = request.form.getlist('quantity[]')
        
        for drug_id, quantity in zip(drug_ids, quantities):
            if drug_id and quantity:
                try:
                    drug_items.append({
                        'drug_id': int(drug_id),
                        'quantity': int(quantity)
                    })
                except ValueError:
                    continue
        
        success, prescription_id, message = create_prescription(
            client_id=client_id,
            prescription_number=prescription_number,
            issue_date=issue_date,
            drug_items=drug_items if drug_items else None
        )
        
        flash(message, 'success' if success else 'danger')
        if success:
            return redirect(url_for('prescription_view', prescription_id=prescription_id))
        else:
            return redirect(url_for('prescription_create'))
    
    # GET - Show form
    clients_list = get_all_clients()
    drugs_list = get_available_drugs()
    return render_template('prescription_form.html', 
                         prescription=None, 
                         clients=clients_list,
                         drugs=drugs_list,
                         user=get_current_user(), 
                         action='Create')

@app.route('/prescriptions/<int:prescription_id>')
@login_required
def prescription_view(prescription_id):
    prescription = get_prescription_by_id(prescription_id)
    if not prescription:
        flash('Prescription not found.', 'danger')
        return redirect(url_for('prescriptions'))
    
    details = get_prescription_details(prescription_id)
    return render_template('prescription_view.html', 
                         prescription=prescription,
                         details=details,
                         user=get_current_user())

@app.route('/prescriptions/<int:prescription_id>/delete', methods=['POST'])
@login_required
@role_required('admin')
def prescription_delete(prescription_id):
    success, message = delete_prescription(prescription_id)
    flash(message, 'success' if success else 'danger')
    return redirect(url_for('prescriptions'))

if __name__ == '__main__':
    app.run(debug=True)
