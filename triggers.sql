-- ====== TRIGGERS ======

-- Drop existing triggers if they exist
DROP TRIGGER IF EXISTS trg_check_expired_drug ON order_detail;
DROP TRIGGER IF EXISTS trg_check_stock_availability ON order_detail;
DROP TRIGGER IF EXISTS trg_auto_update_drug_quantity ON order_detail;
DROP TRIGGER IF EXISTS trg_check_prescription_required ON order_detail;
DROP TRIGGER IF EXISTS trg_auto_calculate_order_discount ON orders;

-- Drop functions if they exist
DROP FUNCTION IF EXISTS check_expired_drug();
DROP FUNCTION IF EXISTS check_stock_availability();
DROP FUNCTION IF EXISTS auto_update_drug_quantity();
DROP FUNCTION IF EXISTS check_prescription_required();
DROP FUNCTION IF EXISTS auto_calculate_order_discount();

-- ====== FUNCTION: Check if drug is expired ======
CREATE OR REPLACE FUNCTION check_expired_drug()
RETURNS TRIGGER AS $$
DECLARE
    drug_expiration DATE;
BEGIN
    SELECT expiration_date INTO drug_expiration
    FROM drug
    WHERE drug_id = NEW.drug_id;

    IF drug_expiration IS NOT NULL AND drug_expiration < CURRENT_DATE THEN
        RAISE EXCEPTION 'Cannot place order: the drug (ID: %) is expired (expired on %)',
            NEW.drug_id, drug_expiration;
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- ====== FUNCTION: Check stock availability ======
CREATE OR REPLACE FUNCTION check_stock_availability()
RETURNS TRIGGER AS $$
DECLARE
    available_quantity INT;
BEGIN
    SELECT quantity INTO available_quantity
    FROM drug
    WHERE drug_id = NEW.drug_id;

    IF available_quantity IS NULL THEN
        RAISE EXCEPTION 'Drug (ID: %) not found', NEW.drug_id;
    END IF;

    IF available_quantity < NEW.quantity THEN
        RAISE EXCEPTION 'Insufficient stock. Available: %, Requested: %',
            available_quantity, NEW.quantity;
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- ====== FUNCTION: Auto-update drug quantity on order ======
CREATE OR REPLACE FUNCTION auto_update_drug_quantity()
RETURNS TRIGGER AS $$
BEGIN
    -- Decrease drug quantity when order detail is inserted
    IF TG_OP = 'INSERT' THEN
        UPDATE drug
        SET quantity = quantity - NEW.quantity
        WHERE drug_id = NEW.drug_id;
        
        -- Check if quantity went negative (shouldn't happen due to check_stock_availability)
        IF (SELECT quantity FROM drug WHERE drug_id = NEW.drug_id) < 0 THEN
            RAISE EXCEPTION 'Drug quantity cannot be negative';
        END IF;
    END IF;
    
    -- Increase drug quantity if order detail is deleted (order cancellation)
    IF TG_OP = 'DELETE' THEN
        UPDATE drug
        SET quantity = quantity + OLD.quantity
        WHERE drug_id = OLD.drug_id;
    END IF;
    
    -- Handle updates (quantity change)
    IF TG_OP = 'UPDATE' THEN
        UPDATE drug
        SET quantity = quantity + OLD.quantity - NEW.quantity
        WHERE drug_id = NEW.drug_id;
        
        -- Check if quantity went negative
        IF (SELECT quantity FROM drug WHERE drug_id = NEW.drug_id) < 0 THEN
            RAISE EXCEPTION 'Drug quantity cannot be negative';
        END IF;
    END IF;
    
    RETURN COALESCE(NEW, OLD);
END;
$$ LANGUAGE plpgsql;

-- ====== FUNCTION: Check prescription requirement ======
CREATE OR REPLACE FUNCTION check_prescription_required()
RETURNS TRIGGER AS $$
DECLARE
    drug_requires_prescription BOOLEAN;
    prescription_exists BOOLEAN;
BEGIN
    -- Get prescription requirement for drug
    SELECT d.requires_prescription INTO drug_requires_prescription
    FROM drug d
    WHERE d.drug_id = NEW.drug_id;
    
    -- If drug requires prescription
    IF drug_requires_prescription = TRUE THEN
        -- Check if prescription_id is provided
        IF NEW.prescription_id IS NULL THEN
            RAISE EXCEPTION 'Drug (ID: %) requires a valid prescription', NEW.drug_id;
        END IF;
        
        -- Verify prescription exists and is valid
        SELECT EXISTS (
            SELECT 1
            FROM prescription p
            WHERE p.prescription_id = NEW.prescription_id
        ) INTO prescription_exists;
        
        IF NOT prescription_exists THEN
            RAISE EXCEPTION 'Invalid prescription ID: %', NEW.prescription_id;
        END IF;
    END IF;
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- ====== CREATE TRIGGERS ======

-- Trigger: Check expired drug before insert/update
CREATE TRIGGER trg_check_expired_drug
BEFORE INSERT OR UPDATE ON order_detail
FOR EACH ROW
EXECUTE FUNCTION check_expired_drug();

-- Trigger: Check stock availability before insert/update
CREATE TRIGGER trg_check_stock_availability
BEFORE INSERT OR UPDATE ON order_detail
FOR EACH ROW
EXECUTE FUNCTION check_stock_availability();

-- Trigger: Check prescription requirement before insert/update
CREATE TRIGGER trg_check_prescription_required
BEFORE INSERT OR UPDATE ON order_detail
FOR EACH ROW
EXECUTE FUNCTION check_prescription_required();

-- Trigger: Auto-update drug quantity after insert/update/delete
CREATE TRIGGER trg_auto_update_drug_quantity
AFTER INSERT OR UPDATE OR DELETE ON order_detail
FOR EACH ROW
EXECUTE FUNCTION auto_update_drug_quantity();

-- ====== FUNCTION: Auto-calculate discount and total_after_discount ======
CREATE OR REPLACE FUNCTION auto_calculate_order_discount()
RETURNS TRIGGER AS $$
DECLARE
    client_passport VARCHAR(20);
    order_day INT;
    discount_percent DECIMAL(5,2) := 0;
BEGIN
    -- Get client's passport number
    SELECT passport_number INTO client_passport
    FROM client
    WHERE client_id = NEW.client_id;
    
    -- If passport exists, check for discount
    IF client_passport IS NOT NULL AND client_passport != '' THEN
        -- Get the day of the order date
        order_day := EXTRACT(DAY FROM COALESCE(NEW.order_date, CURRENT_DATE));
        
        -- Check if order day matches last 2 digits of passport number
        IF LENGTH(client_passport) >= 2 THEN
            IF order_day::VARCHAR = RIGHT(client_passport, 2) THEN
                discount_percent := 10;
            END IF;
        END IF;
    END IF;
    
    -- Calculate total_after_discount using :NEW
    IF NEW.total_before_discount IS NOT NULL THEN
        IF discount_percent > 0 THEN
            NEW.total_after_discount := NEW.total_before_discount * 0.9;
        ELSE
            NEW.total_after_discount := NEW.total_before_discount;
        END IF;
    END IF;
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Trigger: Auto-calculate discount before insert/update on orders
CREATE TRIGGER trg_auto_calculate_order_discount
BEFORE INSERT OR UPDATE ON orders
FOR EACH ROW
EXECUTE FUNCTION auto_calculate_order_discount();

