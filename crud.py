# crud.py - Generic CRUD operations for all entities
from database_connection import get_connection

def get_all_drugs():
    """Get all drugs with full details"""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT d.drug_id, d.name, dg.group_name, m.name AS manufacturer_name,
               d.expiration_date, d.requires_prescription, d.price_per_unit, d.quantity
        FROM drug d
        LEFT JOIN drug_group dg ON d.group_id = dg.group_id
        LEFT JOIN manufacturer m ON d.manufacturer_id = m.manufacturer_id
        ORDER BY d.name
    """)
    results = cur.fetchall()
    conn.close()
    return results

def get_drug_by_id(drug_id):
    """Get a single drug by ID"""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT drug_id, name, group_id, manufacturer_id, expiration_date,
               requires_prescription, price_per_unit, quantity
        FROM drug
        WHERE drug_id = %s
    """, (drug_id,))
    result = cur.fetchone()
    conn.close()
    return result

def create_drug(name, group_id, manufacturer_id, expiration_date, requires_prescription, price_per_unit, quantity):
    """Create a new drug"""
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("""
            INSERT INTO drug (name, group_id, manufacturer_id, expiration_date,
                            requires_prescription, price_per_unit, quantity)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            RETURNING drug_id
        """, (name, group_id, manufacturer_id, expiration_date, requires_prescription, price_per_unit, quantity))
        drug_id = cur.fetchone()[0]
        conn.commit()
        conn.close()
        return True, drug_id, "Drug created successfully"
    except Exception as e:
        conn.rollback()
        conn.close()
        return False, None, f"Error creating drug: {str(e)}"

def update_drug(drug_id, name, group_id, manufacturer_id, expiration_date, requires_prescription, price_per_unit, quantity):
    """Update an existing drug"""
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("""
            UPDATE drug
            SET name = %s, group_id = %s, manufacturer_id = %s, expiration_date = %s,
                requires_prescription = %s, price_per_unit = %s, quantity = %s
            WHERE drug_id = %s
        """, (name, group_id, manufacturer_id, expiration_date, requires_prescription, price_per_unit, quantity, drug_id))
        conn.commit()
        conn.close()
        return True, "Drug updated successfully"
    except Exception as e:
        conn.rollback()
        conn.close()
        return False, f"Error updating drug: {str(e)}"

def delete_drug(drug_id):
    """Delete a drug"""
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("DELETE FROM drug WHERE drug_id = %s", (drug_id,))
        conn.commit()
        conn.close()
        return True, "Drug deleted successfully"
    except Exception as e:
        conn.rollback()
        conn.close()
        return False, f"Error deleting drug: {str(e)}"

def get_all_clients():
    """Get all clients"""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT client_id, full_name, passport_number, passport_series, address FROM client ORDER BY full_name")
    results = cur.fetchall()
    conn.close()
    return results

def get_client_by_id(client_id):
    """Get a single client by ID"""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT client_id, full_name, passport_number, passport_series, address
        FROM client
        WHERE client_id = %s
    """, (client_id,))
    result = cur.fetchone()
    conn.close()
    return result

def create_client(full_name, passport_number=None, passport_series=None, address=None):
    """Create a new client"""
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("""
            INSERT INTO client (full_name, passport_number, passport_series, address)
            VALUES (%s, %s, %s, %s)
            RETURNING client_id
        """, (full_name, passport_number, passport_series, address))
        client_id = cur.fetchone()[0]
        conn.commit()
        conn.close()
        return True, client_id, "Client created successfully"
    except Exception as e:
        conn.rollback()
        conn.close()
        return False, None, f"Error creating client: {str(e)}"

def update_client(client_id, full_name, passport_number=None, passport_series=None, address=None):
    """Update an existing client"""
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("""
            UPDATE client
            SET full_name = %s, passport_number = %s, passport_series = %s, address = %s
            WHERE client_id = %s
        """, (full_name, passport_number, passport_series, address, client_id))
        conn.commit()
        conn.close()
        return True, "Client updated successfully"
    except Exception as e:
        conn.rollback()
        conn.close()
        return False, f"Error updating client: {str(e)}"

def delete_client(client_id):
    """Delete a client"""
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("DELETE FROM client WHERE client_id = %s", (client_id,))
        conn.commit()
        conn.close()
        return True, "Client deleted successfully"
    except Exception as e:
        conn.rollback()
        conn.close()
        return False, f"Error deleting client: {str(e)}"

def get_all_manufacturers():
    """Get all manufacturers"""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT manufacturer_id, name, address, details FROM manufacturer ORDER BY name")
    results = cur.fetchall()
    conn.close()
    return results

def get_all_drug_groups_crud():
    """Get all drug groups for CRUD operations"""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT group_id, group_name, requires_prescription, description FROM drug_group ORDER BY group_name")
    results = cur.fetchall()
    conn.close()
    return results

