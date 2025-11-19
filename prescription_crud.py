# prescription_crud.py - CRUD operations for prescriptions
from database_connection import get_connection
from datetime import date

def get_all_prescriptions(client_id=None):
    """Get all prescriptions, optionally filtered by client_id"""
    conn = get_connection()
    cur = conn.cursor()
    
    if client_id:
        cur.execute("""
            SELECT p.prescription_id, p.prescription_number, p.issue_date, p.client_id, c.full_name
            FROM prescription p
            JOIN client c ON p.client_id = c.client_id
            WHERE p.client_id = %s
            ORDER BY p.issue_date DESC, p.prescription_number
        """, (client_id,))
    else:
        cur.execute("""
            SELECT p.prescription_id, p.prescription_number, p.issue_date, p.client_id, c.full_name
            FROM prescription p
            JOIN client c ON p.client_id = c.client_id
            ORDER BY p.issue_date DESC, p.prescription_number
        """)
    
    results = cur.fetchall()
    conn.close()
    return results

def get_prescription_by_id(prescription_id):
    """Get a single prescription by ID with details"""
    conn = get_connection()
    cur = conn.cursor()
    
    cur.execute("""
        SELECT p.prescription_id, p.prescription_number, p.issue_date, p.client_id, c.full_name
        FROM prescription p
        JOIN client c ON p.client_id = c.client_id
        WHERE p.prescription_id = %s
    """, (prescription_id,))
    
    result = cur.fetchone()
    conn.close()
    return result

def get_prescription_details(prescription_id):
    """Get prescription details (drugs in prescription)"""
    conn = get_connection()
    cur = conn.cursor()
    
    cur.execute("""
        SELECT pd.detail_id, pd.drug_id, d.name, pd.quantity
        FROM prescription_detail pd
        JOIN drug d ON pd.drug_id = d.drug_id
        WHERE pd.prescription_id = %s
    """, (prescription_id,))
    
    results = cur.fetchall()
    conn.close()
    return results

def create_prescription(client_id, prescription_number=None, issue_date=None, drug_items=None):
    """
    Create a new prescription with optional drug items.
    drug_items: list of dicts with keys: drug_id, quantity
    Returns: (success: bool, prescription_id: int or None, message: str)
    """
    conn = get_connection()
    cur = conn.cursor()
    
    try:
        # Generate prescription number if not provided
        if not prescription_number:
            # Format: RX + client_id (6 digits) + date (YYYYMMDD)
            today = issue_date if issue_date else date.today()
            prescription_number = f"RX{str(client_id).zfill(6)}{today.strftime('%Y%m%d')}"
        
        # Check if prescription number already exists
        cur.execute("SELECT prescription_id FROM prescription WHERE prescription_number = %s", (prescription_number,))
        if cur.fetchone():
            conn.close()
            return False, None, f"Prescription number '{prescription_number}' already exists"
        
        # Set issue_date to today if not provided
        if not issue_date:
            issue_date = date.today()
        
        # Create prescription
        cur.execute("""
            INSERT INTO prescription (prescription_number, issue_date, client_id)
            VALUES (%s, %s, %s) RETURNING prescription_id
        """, (prescription_number, issue_date, client_id))
        
        prescription_id = cur.fetchone()[0]
        
        # Add drug items if provided
        if drug_items:
            for item in drug_items:
                drug_id = item.get('drug_id')
                quantity = item.get('quantity', 1)
                
                if drug_id:
                    cur.execute("""
                        INSERT INTO prescription_detail (prescription_id, drug_id, quantity)
                        VALUES (%s, %s, %s)
                    """, (prescription_id, drug_id, quantity))
        
        conn.commit()
        conn.close()
        return True, prescription_id, f"Prescription '{prescription_number}' created successfully!"
    
    except Exception as e:
        conn.rollback()
        conn.close()
        return False, None, f"Error creating prescription: {str(e)}"

def add_drug_to_prescription(prescription_id, drug_id, quantity):
    """Add a drug to an existing prescription"""
    conn = get_connection()
    cur = conn.cursor()
    
    try:
        cur.execute("""
            INSERT INTO prescription_detail (prescription_id, drug_id, quantity)
            VALUES (%s, %s, %s)
        """, (prescription_id, drug_id, quantity))
        
        conn.commit()
        conn.close()
        return True, "Drug added to prescription successfully!"
    
    except Exception as e:
        conn.rollback()
        conn.close()
        return False, f"Error adding drug to prescription: {str(e)}"

def delete_prescription(prescription_id):
    """Delete a prescription (cascade will delete prescription_details)"""
    conn = get_connection()
    cur = conn.cursor()
    
    try:
        cur.execute("DELETE FROM prescription WHERE prescription_id = %s", (prescription_id,))
        conn.commit()
        conn.close()
        return True, "Prescription deleted successfully!"
    
    except Exception as e:
        conn.rollback()
        conn.close()
        return False, f"Error deleting prescription: {str(e)}"

