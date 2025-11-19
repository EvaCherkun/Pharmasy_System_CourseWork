-- ====== STORED PROCEDURES ======

-- Procedure to create an order with all validations
CREATE OR REPLACE PROCEDURE create_order_procedure(
    p_client_id INT,
    p_drug_id INT,
    p_quantity INT,
    p_prescription_number VARCHAR(50) DEFAULT NULL,
    p_created_by_user_id INT DEFAULT NULL,
    OUT p_order_id INT,
    OUT p_success BOOLEAN,
    OUT p_message VARCHAR(255)
) AS $$
DECLARE
    drug_price DECIMAL(10,2);
    drug_requires_prescription BOOLEAN;
    client_passport VARCHAR(20);
    discount_percent DECIMAL(5,2);
    discount_id_val INT;
    total_before DECIMAL(10,2);
    total_after DECIMAL(10,2);
    order_date_val DATE;
BEGIN
    -- Initialize
    p_success := FALSE;
    order_date_val := CURRENT_DATE;
    
    -- Validate drug availability
    IF NOT is_drug_available(p_drug_id, p_quantity) THEN
        p_message := 'Drug is not available (out of stock or expired)';
        RETURN;
    END IF;
    
    -- Get drug price and prescription requirement
    SELECT price_per_unit, requires_prescription
    INTO drug_price, drug_requires_prescription
    FROM drug
    WHERE drug_id = p_drug_id;
    
    -- Validate prescription requirement
    IF NOT validate_prescription_required(p_drug_id, p_prescription_number) THEN
        p_message := 'This drug requires a valid prescription';
        RETURN;
    END IF;
    
    -- Get client passport number for discount calculation
    SELECT passport_number INTO client_passport
    FROM client
    WHERE client_id = p_client_id;
    
    -- Calculate discount
    discount_percent := calculate_discount(client_passport, order_date_val);
    
    -- Get or create discount type
    discount_id_val := get_discount_type_id(discount_percent);
    
    -- Calculate totals
    total_before := drug_price * p_quantity;
    total_after := total_before * (1 - discount_percent / 100);
    
    -- Create order
    INSERT INTO orders (
        client_id,
        discount_id,
        order_date,
        total_before_discount,
        total_after_discount,
        created_by_user_id
    )
    VALUES (
        p_client_id,
        discount_id_val,
        order_date_val,
        total_before,
        total_after,
        p_created_by_user_id
    )
    RETURNING order_id INTO p_order_id;
    
    -- Create order detail
    INSERT INTO order_detail (order_id, drug_id, quantity, prescription_id)
    VALUES (
        p_order_id,
        p_drug_id,
        p_quantity,
        (SELECT prescription_id FROM prescription WHERE prescription_number = p_prescription_number LIMIT 1)
    );
    
    -- Update drug quantity (trigger will handle this, but we can also do it here)
    UPDATE drug
    SET quantity = quantity - p_quantity
    WHERE drug_id = p_drug_id;
    
    p_success := TRUE;
    p_message := 'Order created successfully';
    
EXCEPTION
    WHEN OTHERS THEN
        p_success := FALSE;
        p_message := 'Error creating order: ' || SQLERRM;
        RAISE;
END;
$$ LANGUAGE plpgsql;

-- Procedure to update drug quantity
CREATE OR REPLACE PROCEDURE update_drug_quantity(
    p_drug_id INT,
    p_quantity_change INT,
    OUT p_success BOOLEAN,
    OUT p_message VARCHAR(255)
) AS $$
DECLARE
    current_quantity INT;
BEGIN
    p_success := FALSE;
    
    -- Get current quantity
    SELECT quantity INTO current_quantity
    FROM drug
    WHERE drug_id = p_drug_id;
    
    IF current_quantity IS NULL THEN
        p_message := 'Drug not found';
        RETURN;
    END IF;
    
    -- Check if decrease would result in negative quantity
    IF p_quantity_change < 0 AND (current_quantity + p_quantity_change) < 0 THEN
        p_message := 'Insufficient quantity. Available: ' || current_quantity;
        RETURN;
    END IF;
    
    -- Update quantity
    UPDATE drug
    SET quantity = quantity + p_quantity_change
    WHERE drug_id = p_drug_id;
    
    p_success := TRUE;
    p_message := 'Drug quantity updated successfully';
    
EXCEPTION
    WHEN OTHERS THEN
        p_success := FALSE;
        p_message := 'Error updating quantity: ' || SQLERRM;
        RAISE;
END;
$$ LANGUAGE plpgsql;

