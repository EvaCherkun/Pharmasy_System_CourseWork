-- ====== DATABASE FUNCTIONS ======

-- Function to calculate discount based on passport number and order date
CREATE OR REPLACE FUNCTION calculate_discount(
    p_passport_number VARCHAR(20),
    p_order_date DATE
) RETURNS DECIMAL(5,2) AS $$
DECLARE
    discount_percent DECIMAL(5,2) := 0;
    order_day INT;
BEGIN
    -- If no passport number, no discount
    IF p_passport_number IS NULL OR p_passport_number = '' THEN
        RETURN 0;
    END IF;
    
    -- Get the day of the order date
    order_day := EXTRACT(DAY FROM p_order_date);
    
    -- Check if order day matches last 2 digits of passport number
    IF LENGTH(p_passport_number) >= 2 THEN
        IF order_day::VARCHAR = RIGHT(p_passport_number, 2) THEN
            discount_percent := 10;
        END IF;
    END IF;
    
    RETURN discount_percent;
END;
$$ LANGUAGE plpgsql;

-- Function to validate prescription requirement
CREATE OR REPLACE FUNCTION validate_prescription_required(
    p_drug_id INT,
    p_prescription_number VARCHAR(50)
) RETURNS BOOLEAN AS $$
DECLARE
    requires_prescription BOOLEAN;
BEGIN
    -- Get prescription requirement for drug
    SELECT requires_prescription INTO requires_prescription
    FROM drug
    WHERE drug_id = p_drug_id;
    
    -- If drug requires prescription but none provided, return false
    IF requires_prescription = TRUE AND (p_prescription_number IS NULL OR p_prescription_number = '') THEN
        RETURN FALSE;
    END IF;
    
    RETURN TRUE;
END;
$$ LANGUAGE plpgsql;

-- Function to check if drug is available (not expired and in stock)
CREATE OR REPLACE FUNCTION is_drug_available(
    p_drug_id INT,
    p_quantity INT
) RETURNS BOOLEAN AS $$
DECLARE
    available_quantity INT;
    expiration_date_val DATE;
    current_date_val DATE;
BEGIN
    current_date_val := CURRENT_DATE;
    
    -- Get drug quantity and expiration date
    SELECT quantity, expiration_date 
    INTO available_quantity, expiration_date_val
    FROM drug
    WHERE drug_id = p_drug_id;
    
    -- Check if drug exists
    IF available_quantity IS NULL THEN
        RETURN FALSE;
    END IF;
    
    -- Check if expired
    IF expiration_date_val IS NOT NULL AND expiration_date_val < current_date_val THEN
        RETURN FALSE;
    END IF;
    
    -- Check if enough quantity
    IF available_quantity < p_quantity THEN
        RETURN FALSE;
    END IF;
    
    RETURN TRUE;
END;
$$ LANGUAGE plpgsql;

-- Function to get discount type ID based on discount percentage
CREATE OR REPLACE FUNCTION get_discount_type_id(
    p_discount_percent DECIMAL(5,2)
) RETURNS INT AS $$
DECLARE
    discount_id_val INT;
BEGIN
    -- If no discount, return NULL
    IF p_discount_percent = 0 THEN
        RETURN NULL;
    END IF;
    
    -- Try to find existing discount type
    SELECT discount_id INTO discount_id_val
    FROM discount_type
    WHERE discount_percent = p_discount_percent
    LIMIT 1;
    
    -- If not found, create a new one
    IF discount_id_val IS NULL THEN
        INSERT INTO discount_type (discount_name, discount_percent)
        VALUES ('Passport Day Discount', p_discount_percent)
        RETURNING discount_id INTO discount_id_val;
    END IF;
    
    RETURN discount_id_val;
END;
$$ LANGUAGE plpgsql;

