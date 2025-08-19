INSERT OR IGNORE INTO products (name, features) VALUES
('Acme Wireless Earbuds', '- Bluetooth 5.3\n- 8h battery\n- IPX4'),
('Acme Smartwatch X', '- HR monitor\n- GPS\n- 5-day battery');

INSERT OR IGNORE INTO policies (key, content) VALUES
('warranty', 'Standard 1-year limited warranty against manufacturing defects. Proof of purchase required.'),
('returns',  'Returns accepted within 14 days if unused and in original packaging.');

INSERT OR IGNORE INTO orders (order_id, status, eta) VALUES
('ORD-1001', 'Shipped', '2025-08-20'),
('ORD-1002', 'Processing', '2025-08-19'),
('ORD-1003', 'Delivered', '2025-08-15');