# queries.py
from database_connection import get_connection
from datetime import date, timedelta
from decimal import Decimal

def get_available_drugs():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT d.drug_id, d.name, d.quantity, d.price_per_unit, m.name AS manufacturer,
               d.expiration_date, d.requires_prescription
        FROM drug d
        LEFT JOIN manufacturer m ON d.manufacturer_id = m.manufacturer_id
        WHERE d.quantity > 0
    """)
    drugs = cur.fetchall()
    conn.close()
    return drugs

def get_all_drug_groups():
    """Get all drug groups for dropdown selection"""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT group_id, group_name FROM drug_group ORDER BY group_name")
    groups = cur.fetchall()
    conn.close()
    return groups


def get_orders(client_id=None):
    """
    Повертає список замовлень з деталями, згрупованих по order_id.
    Якщо client_id вказано, повертає тільки замовлення цього клієнта.
    Повертає: список словників з ключами: order_id, client_name, masked_passport, items (список препаратів), 
              total_before_discount, total_after_discount, order_date
    """
    conn = get_connection()
    cur = conn.cursor()
    
    if client_id:
        # Get orders for specific client only
        cur.execute("""
            SELECT o.order_id, c.full_name, c.passport_number, d.name, od.quantity, 
                   o.total_before_discount, o.total_after_discount, o.order_date
            FROM orders o
            JOIN client c ON o.client_id = c.client_id
            JOIN order_detail od ON od.order_id = o.order_id
            JOIN drug d ON od.drug_id = d.drug_id
            WHERE o.client_id = %s
            ORDER BY o.order_date DESC, o.order_id, d.name;
        """, (client_id,))
    else:
        # Get all orders (for admin/pharmacist)
        cur.execute("""
            SELECT o.order_id, c.full_name, c.passport_number, d.name, od.quantity, 
                   o.total_before_discount, o.total_after_discount, o.order_date
            FROM orders o
            JOIN client c ON o.client_id = c.client_id
            JOIN order_detail od ON od.order_id = o.order_id
            JOIN drug d ON od.drug_id = d.drug_id
            ORDER BY o.order_date DESC, o.order_id, d.name;
        """)
    
    orders_raw = cur.fetchall()
    
    # Group orders by order_id
    orders_dict = {}
    for order_id, full_name, passport_number, drug_name, quantity, total_before, total_after, order_date in orders_raw:
        if order_id not in orders_dict:
            masked_passport = None
            if passport_number:
                masked_passport = '*' * (len(passport_number) - 4) + passport_number[-4:]
            orders_dict[order_id] = {
                'order_id': order_id,
                'client_name': full_name,
                'masked_passport': masked_passport,
                'items': [],
                'total_before_discount': total_before,
                'total_after_discount': total_after,
                'order_date': order_date
            }
        
        # Add drug to items list
        orders_dict[order_id]['items'].append({
            'drug_name': drug_name,
            'quantity': quantity
        })
    
    # Convert to list
    orders = list(orders_dict.values())
    conn.close()
    return orders


def create_order_for_client_with_items(client_id, cart_items, created_by_user_id=None):
    """
    Creates an order for a specific client with multiple items from cart.
    cart_items: list of dicts with keys: drug_id, quantity, prescription_number (optional)
    Returns: (success: bool, message: str)
    """
    conn = get_connection()
    cur = conn.cursor()

    try:
        if not cart_items:
            conn.close()
            return False, "Cart is empty"

        # Get client's passport_number for discount calculation
        cur.execute("SELECT passport_number FROM client WHERE client_id=%s", (client_id,))
        client = cur.fetchone()
        if not client:
            conn.close()
            return False, "Client not found"
        
        passport_number = client[0]
        today = date.today()

        # Discount: 10% if day matches last digits of passport
        discount_percent = 0
        if passport_number:
            if str(today.day) in passport_number[-2:]:  # take last 2 digits
                discount_percent = 10

        # Validate all items and calculate totals
        total_before = Decimal('0')
        order_items = []
        
        for item in cart_items:
            drug_id = item['drug_id']
            quantity = item['quantity']
            prescription_number = item.get('prescription_number')

            # Get drug info
            cur.execute("SELECT quantity, price_per_unit, requires_prescription, expiration_date, name FROM drug WHERE drug_id=%s", (drug_id,))
            drug_data = cur.fetchone()
            if not drug_data:
                conn.close()
                return False, f"Drug ID {drug_id} not found"
            
            available_qty, price, requires_prescription, expiration_date, drug_name = drug_data

            if quantity > available_qty:
                conn.close()
                return False, f'Insufficient quantity for {drug_name}. Available: {available_qty}'

            if expiration_date and expiration_date < today:
                conn.close()
                return False, f"{drug_name} has expired"

            if requires_prescription and not prescription_number:
                conn.close()
                return False, f"{drug_name} requires a prescription"

            item_total = Decimal(quantity) * price
            total_before += item_total
            order_items.append({
                'drug_id': drug_id,
                'quantity': quantity,
                'price': price,
                'prescription_number': prescription_number
            })

        total_after_discount = total_before * (Decimal('1') - Decimal(discount_percent) / Decimal('100'))

        # Create order
        cur.execute("""
            INSERT INTO orders (client_id, total_before_discount, total_after_discount, created_by_user_id)
            VALUES (%s, %s, %s, %s) RETURNING order_id
        """, (client_id, total_before, total_after_discount, created_by_user_id))
        order_id = cur.fetchone()[0]

        # Add all items to order_detail
        for item in order_items:
            prescription_id = None
            # If drug requires prescription, we must find prescription_id first
            if item.get('prescription_number'):
                cur.execute("SELECT prescription_id FROM prescription WHERE prescription_number=%s LIMIT 1", (item['prescription_number'],))
                presc_result = cur.fetchone()
                if presc_result:
                    prescription_id = presc_result[0]
                else:
                    # Prescription number provided but not found in database
                    conn.rollback()
                    conn.close()
                    return False, f"Prescription number '{item['prescription_number']}' not found in database"
            
            # Check if drug requires prescription
            cur.execute("SELECT requires_prescription FROM drug WHERE drug_id=%s", (item['drug_id'],))
            drug_req_presc = cur.fetchone()
            if drug_req_presc and drug_req_presc[0] and not prescription_id:
                conn.rollback()
                conn.close()
                return False, f"Drug ID {item['drug_id']} requires a prescription, but none was provided"

            cur.execute("""
                INSERT INTO order_detail (order_id, drug_id, quantity, prescription_id)
                VALUES (%s, %s, %s, %s)
            """, (order_id, item['drug_id'], item['quantity'], prescription_id))

            # Decrease drug quantity
            cur.execute("UPDATE drug SET quantity = quantity - %s WHERE drug_id=%s", (item['quantity'], item['drug_id']))

        conn.commit()
        conn.close()
        return True, f"Order created successfully with {len(order_items)} item(s)!"
    except Exception as e:
        conn.rollback()
        conn.close()
        return False, f"Error creating order: {str(e)}"

def create_order_for_client(client_id, drug_id, quantity, prescription_number=None, created_by_user_id=None):
    """
    Creates an order for a specific client with a single item (used when client creates order themselves).
    Returns: (success: bool, message: str)
    """
    conn = get_connection()
    cur = conn.cursor()

    try:
        # Get client's passport_number for discount calculation
        cur.execute("SELECT passport_number FROM client WHERE client_id=%s", (client_id,))
        client = cur.fetchone()
        if not client:
            conn.close()
            return False, "Client not found"
        
        passport_number = client[0]

        # Get drug info
        cur.execute("SELECT quantity, price_per_unit, requires_prescription, expiration_date FROM drug WHERE drug_id=%s", (drug_id,))
        drug_data = cur.fetchone()
        if not drug_data:
            conn.close()
            return False, "Drug not found"
        
        available_qty, price, requires_prescription, expiration_date = drug_data

        if quantity > available_qty:
            conn.close()
            return False, f'Insufficient drugs. Available: {available_qty}'

        today = date.today()
        if expiration_date and expiration_date < today:
            conn.close()
            return False, "Drug has expired"

        if requires_prescription and not prescription_number:
            conn.close()
            return False, "This drug requires a prescription"

        # Discount: 10% if day matches last digits of passport
        discount_percent = 0
        if passport_number:
            if str(today.day) in passport_number[-2:]:  # take last 2 digits
                discount_percent = 10

        total = Decimal(quantity) * price
        total_after_discount = total * (Decimal('1') - Decimal(discount_percent) / Decimal('100'))

        # Create order
        cur.execute("""
            INSERT INTO orders (client_id, total_before_discount, total_after_discount, created_by_user_id)
            VALUES (%s, %s, %s, %s) RETURNING order_id
        """, (client_id, total, total_after_discount, created_by_user_id))
        order_id = cur.fetchone()[0]

        # Add to order_detail - find prescription_id first if needed
        prescription_id = None
        if prescription_number:
            cur.execute("SELECT prescription_id FROM prescription WHERE prescription_number=%s LIMIT 1", (prescription_number,))
            presc_result = cur.fetchone()
            if presc_result:
                prescription_id = presc_result[0]
            else:
                # Prescription number provided but not found
                conn.rollback()
                conn.close()
                return False, f"Prescription number '{prescription_number}' not found in database"
        
        # Check if drug requires prescription but none provided
        if requires_prescription and not prescription_id:
            conn.rollback()
            conn.close()
            return False, "This drug requires a prescription, but none was provided"

        cur.execute("""
            INSERT INTO order_detail (order_id, drug_id, quantity, prescription_id)
            VALUES (%s, %s, %s, %s)
        """, (order_id, drug_id, quantity, prescription_id))

        # Decrease drug quantity
        cur.execute("UPDATE drug SET quantity = quantity - %s WHERE drug_id=%s", (quantity, drug_id))

        conn.commit()
        conn.close()
        return True, "Order created successfully!"
    except Exception as e:
        conn.rollback()
        conn.close()
        return False, f"Error creating order: {str(e)}"

def create_order(client_first_name, client_last_name, drug_id, quantity, passport_number=None, prescription_number=None):
    """
    Creates an order for a client (used by staff).
    If client doesn't exist yet, creates a new one.
    Checks drug availability, calculates cost and discount.
    Returns: (success: bool, message: str)
    """
    conn = get_connection()
    cur = conn.cursor()

    full_name = f"{client_first_name} {client_last_name}"

    # Get client_id
    cur.execute("SELECT client_id, passport_number FROM client WHERE full_name=%s", (full_name,))
    client = cur.fetchone()
    if not client:
        cur.execute(
            "INSERT INTO client (full_name, passport_number) VALUES (%s, %s) RETURNING client_id",
            (full_name, passport_number)
        )
        client_id = cur.fetchone()[0]
    else:
        client_id = client[0]
        # If passport wasn't set before but now provided, update it
        if not client[1] and passport_number:
            cur.execute("UPDATE client SET passport_number=%s WHERE client_id=%s", (passport_number, client_id))
        passport_number = client[1] or passport_number

    # Get drug info
    cur.execute("SELECT quantity, price_per_unit, requires_prescription, expiration_date FROM drug WHERE drug_id=%s", (drug_id,))
    drug_data = cur.fetchone()
    if not drug_data:
        conn.close()
        return False, "Drug not found"
    
    available_qty, price, requires_prescription, expiration_date = drug_data

    if quantity > available_qty:
        conn.close()
        return False, f'Insufficient drugs. Available: {available_qty}'

    today = date.today()
    if expiration_date and expiration_date < today:
        conn.close()
        return False, "Drug has expired"

    if requires_prescription and not prescription_number:
        conn.close()
        return False, "This drug requires a prescription"

    # Discount: 10% if day matches last digits of passport
    discount_percent = 0
    if passport_number:
        if str(today.day) in passport_number[-2:]:  # take last 2 digits
            discount_percent = 10

    total = Decimal(quantity) * price
    total_after_discount = total * (Decimal('1') - Decimal(discount_percent) / Decimal('100'))

    # Create order
    cur.execute("""
        INSERT INTO orders (client_id, total_before_discount, total_after_discount)
        VALUES (%s, %s, %s) RETURNING order_id
    """, (client_id, total, total_after_discount))
    order_id = cur.fetchone()[0]

    # Add to order_detail
    cur.execute("""
        INSERT INTO order_detail (order_id, drug_id, quantity)
        VALUES (%s, %s, %s)
    """, (order_id, drug_id, quantity))

    # Decrease drug quantity
    cur.execute("UPDATE drug SET quantity = quantity - %s WHERE drug_id=%s", (quantity, drug_id))

    conn.commit()
    conn.close()
    return True, "Order created successfully!"


# ====== REQUIRED QUERIES ======

def get_drug_group_largest_quantity():
    """
    Query 1: Determine which drug group has the largest quantity in the pharmacy.
    Returns: list of tuples (group_name, total_quantity)
    """
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT dg.group_name, COALESCE(SUM(d.quantity), 0) AS total_quantity
        FROM drug_group dg
        LEFT JOIN drug d ON dg.group_id = d.group_id
        GROUP BY dg.group_id, dg.group_name
        ORDER BY total_quantity DESC
        LIMIT 1;
    """)
    result = cur.fetchone()
    conn.close()
    return result if result else (None, 0)


def get_average_order_cost_per_client():
    """
    Query 2: Determine the average order cost per client over the last 6 months.
    Returns: list of tuples (client_id, full_name, average_order_cost)
    """
    conn = get_connection()
    cur = conn.cursor()
    six_months_ago = date.today() - timedelta(days=180)
    cur.execute("""
        SELECT c.client_id, c.full_name, 
               COALESCE(AVG(o.total_after_discount), 0) AS average_order_cost
        FROM client c
        LEFT JOIN orders o ON c.client_id = o.client_id
            AND o.order_date >= %s
        GROUP BY c.client_id, c.full_name
        HAVING COUNT(o.order_id) > 0
        ORDER BY average_order_cost DESC;
    """, (six_months_ago,))
    results = cur.fetchall()
    conn.close()
    return results


def get_most_expensive_order_date_per_client():
    """
    Query 3: Determine the date of the most expensive order for each client.
    Returns: list of tuples (client_id, full_name, order_date, max_total)
    """
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        WITH max_orders AS (
            SELECT o.client_id, MAX(o.total_after_discount) AS max_total
            FROM orders o
            GROUP BY o.client_id
        )
        SELECT c.client_id, c.full_name, o.order_date, o.total_after_discount
        FROM client c
        JOIN max_orders mo ON c.client_id = mo.client_id
        JOIN orders o ON c.client_id = o.client_id 
            AND o.total_after_discount = mo.max_total
        ORDER BY c.client_id, o.order_date DESC;
    """)
    results = cur.fetchall()
    conn.close()
    return results


def get_top_15_most_purchased_drugs():
    """
    Query 4: Determine the TOP 15 drugs purchased most frequently.
    Returns: list of tuples (drug_id, drug_name, purchase_count, total_quantity)
    """
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT d.drug_id, d.name, 
               COUNT(od.order_detail_id) AS purchase_count,
               SUM(od.quantity) AS total_quantity
        FROM drug d
        JOIN order_detail od ON d.drug_id = od.drug_id
        GROUP BY d.drug_id, d.name
        ORDER BY purchase_count DESC, total_quantity DESC
        LIMIT 15;
    """)
    results = cur.fetchall()
    conn.close()
    return results


def get_orders_previous_week_by_group(group_id):
    """
    Query 5: Determine the list of orders from the previous week that contain drugs from a specified group.
    Returns: list of tuples (order_id, order_date, client_name, drug_name, quantity, total_after_discount)
    """
    conn = get_connection()
    cur = conn.cursor()
    one_week_ago = date.today() - timedelta(days=7)
    cur.execute("""
        SELECT DISTINCT o.order_id, o.order_date, c.full_name AS client_name,
               d.name AS drug_name, od.quantity, o.total_after_discount
        FROM orders o
        JOIN client c ON o.client_id = c.client_id
        JOIN order_detail od ON o.order_id = od.order_id
        JOIN drug d ON od.drug_id = d.drug_id
        WHERE o.order_date >= %s
        AND d.group_id = %s
        ORDER BY o.order_date DESC, o.order_id;
    """, (one_week_ago, group_id))
    results = cur.fetchall()
    conn.close()
    return results


def get_top_clients_by_orders_and_amount():
    """
    Query 6: Determine the clients who made the most orders and the clients whose orders total the highest amount.
    Returns: tuple of two lists:
        - (clients_with_most_orders: list of tuples (client_id, full_name, order_count))
        - (clients_with_highest_total: list of tuples (client_id, full_name, total_amount))
    """
    conn = get_connection()
    cur = conn.cursor()
    
    # Clients with most orders
    cur.execute("""
        SELECT c.client_id, c.full_name, COUNT(o.order_id) AS order_count
        FROM client c
        JOIN orders o ON c.client_id = o.client_id
        GROUP BY c.client_id, c.full_name
        ORDER BY order_count DESC
        LIMIT 10;
    """)
    most_orders = cur.fetchall()
    
    # Clients with highest total amount
    cur.execute("""
        SELECT c.client_id, c.full_name, 
               COALESCE(SUM(o.total_after_discount), 0) AS total_amount
        FROM client c
        JOIN orders o ON c.client_id = o.client_id
        GROUP BY c.client_id, c.full_name
        ORDER BY total_amount DESC
        LIMIT 10;
    """)
    highest_total = cur.fetchall()
    
    conn.close()
    return most_orders, highest_total
