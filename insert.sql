-- ====== INSERT INTO drug_group ======

INSERT INTO drug_group (group_id, group_name, requires_prescription, description) VALUES
(1, 'Antibiotics', TRUE, 'Medicines used to treat bacterial infections'),
(2, 'Painkillers', FALSE, 'Analgesics for pain relief'),
(3, 'Antiseptics', FALSE, 'Products used to prevent infection'),
(4, 'Vitamins', FALSE, 'Dietary supplements for health support'),
(5, 'Cold & Flu', FALSE, 'Medicines for cold and flu symptoms'),
(6, 'Cardiovascular', TRUE, 'Drugs for heart and blood vessel conditions'),
(7, 'Gastrointestinal', FALSE, 'Medicines for digestion and stomach issues'),
(8, 'Hormonal', TRUE, 'Hormonal therapy and related products');

-- ====== INSERT INTO manufacturer ======

INSERT INTO manufacturer (name, address, details) VALUES
('Darnitsa', 'Kyiv, Ukraine', 'One of the largest pharmaceutical manufacturers in Ukraine'),
('Farmak', 'Kyiv, Ukraine', 'Leading Ukrainian pharmaceutical company'),
('Arterium', 'Kyiv, Ukraine', 'Includes Kyivmedpreparat and Galychpharm'),
('Zentiva', 'Prague, Czech Republic', 'European generic drug manufacturer'),
('Sandoz', 'Holzkirchen, Germany', 'Global generic pharmaceutical division of Novartis'),
('Pfizer', 'New York, USA', 'Global pharmaceutical corporation'),
('Bayer', 'Leverkusen, Germany', 'Major global life science company'),
('GSK', 'London, UK', 'Large British multinational healthcare company');

-- ====== INSERT INTO drug ======

INSERT INTO drug (name, group_id, expiration_date, requires_prescription, price_per_unit, quantity, manufacturer_id) VALUES
('Amoxicillin', 1, '2026-04-01', TRUE, 120.00, 250, 1),
('Azithromycin', 1, '2026-08-15', TRUE, 190.00, 180, 2),
('Paracetamol', 2, '2027-02-10', FALSE, 30.00, 500, 1),
('Ibuprofen', 2, '2026-11-20', FALSE, 45.00, 400, 2),
('Miramistin', 3, '2027-05-12', FALSE, 150.00, 300, 3),
('Vitamin C', 4, '2028-01-01', FALSE, 80.00, 600, 4),
('Theraflu', 5, '2026-12-30', FALSE, 160.00, 200, 7),
('Corvalol', 6, '2029-09-20', TRUE, 50.00, 500, 1),
('Omeprazole', 7, '2027-03-11', FALSE, 90.00, 350, 6),
('Levothyroxine', 8, '2027-07-07', TRUE, 200.00, 150, 8);

-- ====== ADD MORE DRUGS TO THE DATABASE ======
-- This script adds a comprehensive list of drugs as you would find in a real pharmacy system

INSERT INTO drug (name, group_id, expiration_date, requires_prescription, price_per_unit, quantity, manufacturer_id) VALUES
-- Antibiotics (Group 1)
('Ciprofloxacin', 1, '2026-09-15', TRUE, 140.00, 220, 2),
('Doxycycline', 1, '2027-01-20', TRUE, 110.00, 180, 3),
('Ceftriaxone', 1, '2026-11-30', TRUE, 250.00, 100, 4),
('Erythromycin', 1, '2027-03-15', TRUE, 95.00, 200, 1),
('Clarithromycin', 1, '2027-05-20', TRUE, 165.00, 160, 2),
('Levofloxacin', 1, '2026-12-10', TRUE, 180.00, 140, 3),
('Metronidazole', 1, '2027-08-25', TRUE, 75.00, 250, 4),
('Cefuroxime', 1, '2027-02-18', TRUE, 200.00, 120, 5),

-- Painkillers & Anti-inflammatory (Group 2)
('Aspirin', 2, '2028-06-15', FALSE, 25.00, 800, 1),
('Naproxen', 2, '2027-08-10', FALSE, 55.00, 350, 2),
('Diclofenac', 2, '2027-04-25', FALSE, 65.00, 280, 3),
('Ketorolac', 2, '2026-12-31', TRUE, 75.00, 150, 4),
('Meloxicam', 2, '2027-09-30', TRUE, 85.00, 180, 5),
('Celecoxib', 2, '2027-11-15', TRUE, 120.00, 140, 6),
('Tramadol', 2, '2027-07-20', TRUE, 95.00, 160, 7),
('Codeine', 2, '2027-10-05', TRUE, 110.00, 130, 8),
('Morphine', 2, '2027-06-12', TRUE, 250.00, 80, 1),

-- Antiseptics & Disinfectants (Group 3)
('Chlorhexidine', 3, '2027-10-05', FALSE, 120.00, 400, 1),
('Hydrogen Peroxide', 3, '2028-03-20', FALSE, 40.00, 500, 2),
('Betadine', 3, '2027-07-18', FALSE, 95.00, 320, 3),
('Iodine Solution', 3, '2028-01-10', FALSE, 50.00, 450, 4),
('Ethanol 70%', 3, '2028-05-25', FALSE, 35.00, 600, 1),
('Benzalkonium Chloride', 3, '2027-12-30', FALSE, 60.00, 380, 2),

-- Vitamins & Supplements (Group 4)
('Vitamin D', 4, '2028-12-31', FALSE, 100.00, 450, 4),
('Vitamin B12', 4, '2028-05-15', FALSE, 85.00, 380, 5),
('Multivitamin', 4, '2028-08-20', FALSE, 120.00, 550, 6),
('Calcium', 4, '2029-01-10', FALSE, 70.00, 600, 1),
('Iron Supplement', 4, '2028-07-15', FALSE, 65.00, 420, 2),
('Folic Acid', 4, '2028-11-20', FALSE, 45.00, 500, 3),
('Zinc', 4, '2028-09-10', FALSE, 55.00, 480, 4),
('Magnesium', 4, '2028-12-05', FALSE, 75.00, 400, 5),
('Omega-3', 4, '2028-10-30', FALSE, 150.00, 350, 6),
('Vitamin E', 4, '2028-08-15', FALSE, 90.00, 380, 7),

-- Cold & Flu (Group 5)
('Coldrex', 5, '2027-02-28', FALSE, 145.00, 250, 7),
('Fervex', 5, '2027-05-10', FALSE, 135.00, 200, 8),
('Antigrippin', 5, '2027-09-15', FALSE, 125.00, 300, 1),
('Teraflu', 5, '2027-11-20', FALSE, 155.00, 220, 2),
('Grippostad', 5, '2027-08-10', FALSE, 140.00, 240, 3),
('Rinza', 5, '2027-12-25', FALSE, 130.00, 260, 4),
('Nurofen Cold', 5, '2027-10-15', FALSE, 160.00, 200, 5),
('Strepsils', 5, '2028-01-30', FALSE, 85.00, 400, 6),

-- Cardiovascular (Group 6)
('Amlodipine', 6, '2027-11-20', TRUE, 95.00, 200, 5),
('Metoprolol', 6, '2027-06-30', TRUE, 110.00, 180, 6),
('Atorvastatin', 6, '2028-02-15', TRUE, 180.00, 160, 7),
('Lisinopril', 6, '2027-10-10', TRUE, 105.00, 190, 8),
('Enalapril', 6, '2027-09-25', TRUE, 100.00, 200, 1),
('Bisoprolol', 6, '2027-12-10', TRUE, 115.00, 170, 2),
('Ramipril', 6, '2027-11-05', TRUE, 125.00, 160, 3),
('Losartan', 6, '2028-01-20', TRUE, 130.00, 150, 4),
('Valsartan', 6, '2027-10-30', TRUE, 140.00, 140, 5),
('Carvedilol', 6, '2027-08-15', TRUE, 150.00, 130, 6),
('Warfarin', 6, '2027-12-20', TRUE, 85.00, 180, 7),
('Aspirin Cardio', 6, '2028-06-30', FALSE, 40.00, 600, 1),

-- Gastrointestinal (Group 7)
('Ranitidine', 7, '2027-09-25', FALSE, 70.00, 400, 1),
('Lactulose', 7, '2028-04-12', FALSE, 85.00, 350, 2),
('Metoclopramide', 7, '2027-12-05', TRUE, 60.00, 280, 3),
('Domperidone', 7, '2027-08-20', TRUE, 75.00, 300, 4),
('Pantoprazole', 7, '2027-11-15', TRUE, 95.00, 320, 5),
('Lansoprazole', 7, '2027-10-05', TRUE, 90.00, 340, 6),
('Esomeprazole', 7, '2027-09-20', TRUE, 100.00, 310, 7),
('Famotidine', 7, '2027-12-30', FALSE, 65.00, 380, 8),
('Bismuth Subsalicylate', 7, '2028-02-28', FALSE, 55.00, 420, 1),
('Simethicone', 7, '2028-05-15', FALSE, 45.00, 500, 2),
('Loperamide', 7, '2027-11-10', FALSE, 50.00, 450, 3),
('Drotaverine', 7, '2027-10-25', FALSE, 40.00, 480, 4),

-- Hormonal & Endocrine (Group 8)
('Insulin', 8, '2027-05-30', TRUE, 350.00, 120, 5),
('Metformin', 8, '2027-11-15', TRUE, 90.00, 200, 6),
('Prednisone', 8, '2027-07-25', TRUE, 130.00, 140, 7),
('Hydrocortisone', 8, '2027-09-10', TRUE, 110.00, 160, 8),
('Dexamethasone', 8, '2027-08-15', TRUE, 120.00, 150, 1),
('Levothyroxine', 8, '2027-07-07', TRUE, 200.00, 150, 8),
('Glipizide', 8, '2027-12-20', TRUE, 95.00, 180, 2),
('Glibenclamide', 8, '2027-11-30', TRUE, 85.00, 190, 3),
('Pioglitazone', 8, '2027-10-15', TRUE, 160.00, 130, 4),

-- Additional Common Medications (will need to add more groups or use existing)
-- Antihistamines (can use Group 5 or create new)
('Loratadine', 5, '2028-03-15', FALSE, 60.00, 450, 1),
('Cetirizine', 5, '2028-04-20', FALSE, 55.00, 480, 2),
('Fexofenadine', 5, '2028-05-10', TRUE, 75.00, 380, 3),
('Diphenhydramine', 5, '2027-12-25', FALSE, 45.00, 500, 4),

-- Antacids (Group 7)
('Aluminum Hydroxide', 7, '2028-06-30', FALSE, 35.00, 600, 5),
('Magnesium Hydroxide', 7, '2028-07-15', FALSE, 40.00, 580, 6),
('Calcium Carbonate', 7, '2028-08-20', FALSE, 30.00, 650, 7),

-- Topical Medications (can use Group 3)
('Hydrocortisone Cream', 3, '2027-11-30', FALSE, 85.00, 350, 8),
('Clotrimazole Cream', 3, '2027-10-15', FALSE, 70.00, 400, 1),
('Miconazole', 3, '2027-12-20', FALSE, 75.00, 380, 2),
('Betamethasone Cream', 3, '2027-09-25', TRUE, 95.00, 320, 3),

-- Eye Drops (can use Group 3)
('Artificial Tears', 3, '2028-02-28', FALSE, 50.00, 450, 4),
('Chloramphenicol Eye Drops', 3, '2027-11-15', TRUE, 65.00, 350, 5),
('Tobramycin Eye Drops', 3, '2027-10-10', TRUE, 80.00, 300, 6),

-- Nasal Sprays (Group 5)
('Saline Nasal Spray', 5, '2028-04-15', FALSE, 45.00, 500, 7),
('Oxymetazoline', 5, '2027-12-30', FALSE, 55.00, 420, 8),
('Fluticasone Nasal', 5, '2027-11-20', TRUE, 120.00, 280, 1),

-- Sleep Aids (can use Group 2 or create new)
('Melatonin', 2, '2028-03-20', FALSE, 70.00, 400, 2),
('Zolpidem', 2, '2027-10-25', TRUE, 130.00, 200, 3),

-- Allergy Medications (Group 5)
('Epinephrine Auto-injector', 5, '2027-09-15', TRUE, 450.00, 100, 4),
('Montelukast', 5, '2027-11-10', TRUE, 110.00, 250, 5);


-- More Antibiotics (Group 1)
('Penicillin V', 1, '2027-04-10', TRUE, 80.00, 250, 1),
('Cephalexin', 1, '2027-06-20', TRUE, 105.00, 220, 2),
('Tetracycline', 1, '2027-03-15', TRUE, 90.00, 200, 3),
('Vancomycin', 1, '2027-08-30', TRUE, 320.00, 80, 4),
('Gentamicin', 1, '2027-05-25', TRUE, 180.00, 150, 5),

-- More Painkillers (Group 2)
('Acetaminophen', 2, '2028-09-15', FALSE, 28.00, 750, 1),
('Indomethacin', 2, '2027-10-20', TRUE, 70.00, 200, 2),
('Piroxicam', 2, '2027-11-30', TRUE, 80.00, 180, 3),
('Gabapentin', 2, '2027-12-15', TRUE, 140.00, 160, 4),
('Pregabalin', 2, '2027-09-25', TRUE, 160.00, 140, 5),

-- More Antiseptics & Topical (Group 3)
('Neomycin Ointment', 3, '2027-10-10', FALSE, 90.00, 320, 1),
('Polymyxin B', 3, '2027-11-20', TRUE, 110.00, 280, 2),
('Fusidic Acid Cream', 3, '2027-12-05', TRUE, 125.00, 250, 3),
('Terbinafine Cream', 3, '2027-09-15', FALSE, 100.00, 340, 4),
('Nystatin Cream', 3, '2027-10-30', TRUE, 85.00, 300, 5),
('Calamine Lotion', 3, '2028-06-20', FALSE, 55.00, 450, 6),
('Aloe Vera Gel', 3, '2028-08-15', FALSE, 45.00, 500, 7),

-- More Vitamins (Group 4)
('Vitamin A', 4, '2028-10-20', FALSE, 95.00, 400, 1),
('Vitamin K', 4, '2028-11-15', FALSE, 80.00, 420, 2),
('Biotin', 4, '2028-12-10', FALSE, 70.00, 450, 3),
('Coenzyme Q10', 4, '2028-09-30', FALSE, 180.00, 300, 4),
('Probiotics', 4, '2027-12-31', FALSE, 130.00, 380, 5),
('Glucosamine', 4, '2028-10-15', FALSE, 160.00, 320, 6),
('Chondroitin', 4, '2028-11-20', FALSE, 150.00, 310, 7),

-- More Cold & Flu / Allergy (Group 5)
('Phenylephrine', 5, '2027-11-30', FALSE, 50.00, 480, 1),
('Pseudoephedrine', 5, '2027-12-20', TRUE, 60.00, 400, 2),
('Guaifenesin', 5, '2028-01-15', FALSE, 55.00, 460, 3),
('Dextromethorphan', 5, '2028-02-28', FALSE, 50.00, 500, 4),
('Bromhexine', 5, '2027-12-10', FALSE, 65.00, 420, 5),
('Acetylcysteine', 5, '2027-11-25', TRUE, 95.00, 350, 6),
('Desloratadine', 5, '2028-03-20', TRUE, 85.00, 360, 7),
('Levocetirizine', 5, '2028-04-15', TRUE, 90.00, 340, 8),
('Budesonide Nasal', 5, '2027-10-25', TRUE, 140.00, 280, 1),
('Cromolyn Nasal', 5, '2027-12-05', TRUE, 110.00, 300, 2),

-- More Cardiovascular (Group 6)
('Digoxin', 6, '2027-11-15', TRUE, 95.00, 180, 1),
('Furosemide', 6, '2027-10-20', TRUE, 60.00, 250, 2),
('Hydrochlorothiazide', 6, '2027-12-30', TRUE, 55.00, 280, 3),
('Spironolactone', 6, '2027-11-25', TRUE, 75.00, 220, 4),
('Clopidogrel', 6, '2028-01-20', TRUE, 170.00, 160, 5),
('Ticagrelor', 6, '2027-12-15', TRUE, 220.00, 130, 6),
('Rivaroxaban', 6, '2028-02-10', TRUE, 280.00, 120, 7),
('Dabigatran', 6, '2027-11-30', TRUE, 260.00, 125, 8),
('Nitroglycerin', 6, '2027-09-20', TRUE, 120.00, 200, 1),
('Isosorbide', 6, '2027-10-15', TRUE, 100.00, 210, 2),

-- More Gastrointestinal (Group 7)
('Sucralfate', 7, '2027-11-20', TRUE, 85.00, 320, 1),
('Misoprostol', 7, '2027-10-10', TRUE, 95.00, 300, 2),
('Budesonide Oral', 7, '2027-12-25', TRUE, 150.00, 240, 3),
('Mesalamine', 7, '2027-11-15', TRUE, 180.00, 200, 4),
('Sulfasalazine', 7, '2027-10-30', TRUE, 120.00, 260, 5),
('Ondansetron', 7, '2027-12-10', TRUE, 110.00, 280, 6),
('Granisetron', 7, '2027-11-05', TRUE, 140.00, 250, 7),
('Dimenhydrinate', 7, '2028-01-30', FALSE, 50.00, 480, 8),
('Meclizine', 7, '2028-02-15', FALSE, 55.00, 450, 1),
('Scopolamine', 7, '2027-12-20', TRUE, 90.00, 300, 2),
('Psyllium', 7, '2028-06-30', FALSE, 40.00, 600, 3),
('Methylcellulose', 7, '2028-07-15', FALSE, 35.00, 650, 4),

-- More Hormonal (Group 8)
('Thyroxine', 8, '2027-10-20', TRUE, 95.00, 200, 1),
('Liothyronine', 8, '2027-11-15', TRUE, 110.00, 180, 2),
('Propylthiouracil', 8, '2027-09-25', TRUE, 120.00, 160, 3),
('Methimazole', 8, '2027-10-10', TRUE, 115.00, 170, 4),
('Estradiol', 8, '2027-12-30', TRUE, 140.00, 150, 5),
('Progesterone', 8, '2027-11-20', TRUE, 130.00, 160, 6),
('Testosterone', 8, '2027-10-05', TRUE, 200.00, 120, 7),
('Finasteride', 8, '2027-12-15', TRUE, 160.00, 140, 8),
('Spironolactone Hormone', 8, '2027-11-30', TRUE, 125.00, 150, 1),

-- Additional Common OTC Medications
-- Sleep & Anxiety (Group 2)
('Valerian Root', 2, '2028-05-20', FALSE, 60.00, 400, 1),
('Passionflower', 2, '2028-06-15', FALSE, 55.00, 420, 2),
('Diazepam', 2, '2027-10-25', TRUE, 120.00, 200, 3),
('Alprazolam', 2, '2027-11-20', TRUE, 130.00, 180, 4),
('Lorazepam', 2, '2027-12-10', TRUE, 125.00, 190, 5),

-- Skin Care (Group 3)
('Salicylic Acid', 3, '2028-04-30', FALSE, 65.00, 400, 1),
('Benzoyl Peroxide', 3, '2028-05-15', FALSE, 70.00, 380, 2),
('Retinol Cream', 3, '2028-03-20', FALSE, 150.00, 300, 3),
('Tea Tree Oil', 3, '2028-07-10', FALSE, 80.00, 350, 4),
('Eucalyptus Oil', 3, '2028-06-25', FALSE, 55.00, 450, 5),

-- Respiratory (Group 5)
('Salbutamol Inhaler', 5, '2027-11-15', TRUE, 180.00, 200, 1),
('Ipratropium Inhaler', 5, '2027-12-20', TRUE, 200.00, 180, 2),
('Budesonide Inhaler', 5, '2027-10-30', TRUE, 220.00, 170, 3),
('Formoterol', 5, '2027-11-25', TRUE, 250.00, 150, 4),
('Theophylline', 5, '2027-12-10', TRUE, 95.00, 220, 5);


-- Verify the insertions
SELECT COUNT(*) as total_drugs FROM drug;
SELECT group_id, COUNT(*) as count FROM drug GROUP BY group_id ORDER BY group_id;

-- ====== ADD CLIENT USERS TO DATABASE ======
-- Client 1: Alice Smith
INSERT INTO client (full_name, passport_number, passport_series, address)
VALUES ('Alice Smith', '987654321', 'CD', '456 Oak Avenue, Kyiv')
ON CONFLICT DO NOTHING;

INSERT INTO users (username, password_hash, role, full_name, email, client_id)
SELECT
    'alice',
    'pbkdf2:sha256:600000$gNRw1GzDQN6rrx99$e73e26b0aeac3a403c0283b9b35875b2ef285823c8b13f2a993e3c48a747189c',
    'client',
    'Alice Smith',
    'alice@example.com',
    client_id
FROM client
WHERE full_name = 'Alice Smith'
LIMIT 1
ON CONFLICT (username) DO NOTHING;

-- Client 2: Bob Johnson
INSERT INTO client (full_name, passport_number, passport_series, address)
VALUES ('Bob Johnson', '555666777', 'EF', '789 Pine Street, Kyiv')
ON CONFLICT DO NOTHING;

INSERT INTO users (username, password_hash, role, full_name, email, client_id)
SELECT
    'bob',
    'pbkdf2:sha256:600000$IxwVhWCSUjmSJ018$8e5bfba169a2778450bd1851dfdb29291f6ef90ca136516b50df80679af6b4e9',
    'client',
    'Bob Johnson',
    'bob@example.com',
    client_id
FROM client
WHERE full_name = 'Bob Johnson'
LIMIT 1
ON CONFLICT (username) DO NOTHING;

-- ====== ADD TEST PRESCRIPTIONS ======
-- Створюємо тестові рецепти для перших кількох клієнтів
INSERT INTO prescription (prescription_number, issue_date, client_id)
SELECT 
    'RX' || LPAD(client_id::TEXT, 6, '0') || TO_CHAR(CURRENT_DATE, 'YYYYMMDD') AS prescription_number,
    CURRENT_DATE AS issue_date,
    client_id
FROM client
WHERE client_id IN (
    SELECT client_id FROM client ORDER BY client_id LIMIT 5
)
ON CONFLICT (prescription_number) DO NOTHING;