const express = require('express');
const cors = require('cors');
const sqlite3 = require('sqlite3').verbose();
const bcrypt = require('bcryptjs');
const jwt = require('jsonwebtoken');
const multer = require('multer');
const path = require('path');
const fs = require('fs');
const { v4: uuidv4 } = require('uuid');

const app = express();
const PORT = process.env.PORT || 5000;
const JWT_SECRET = process.env.JWT_SECRET || 'your-secret-key';

// Middleware
app.use(cors());
app.use(express.json());
app.use('/uploads', express.static('uploads'));

// Create uploads directory if it doesn't exist
if (!fs.existsSync('uploads')) {
    fs.mkdirSync('uploads');
}

// Multer configuration for file uploads
const storage = multer.diskStorage({
    destination: (req, file, cb) => {
        cb(null, 'uploads/');
    },
    filename: (req, file, cb) => {
        cb(null, Date.now() + '-' + Math.round(Math.random() * 1E9) + path.extname(file.originalname));
    }
});

const upload = multer({ storage: storage });

// Database setup
const db = new sqlite3.Database('./store.db', (err) => {
    if (err) {
        console.error('Error opening database:', err.message);
    } else {
        console.log('Connected to SQLite database');
        initializeDatabase();
    }
});

function initializeDatabase() {
    // Users table
    db.run(`CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        role TEXT DEFAULT 'user',
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )`);

    // Products table
    db.run(`CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        description TEXT,
        category TEXT NOT NULL,
        price REAL NOT NULL,
        cost REAL NOT NULL,
        stock_quantity INTEGER NOT NULL DEFAULT 0,
        min_stock_level INTEGER DEFAULT 10,
        sku TEXT UNIQUE NOT NULL,
        barcode TEXT,
        image_url TEXT,
        supplier TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )`);

    // Sales table
    db.run(`CREATE TABLE IF NOT EXISTS sales (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        total_amount REAL NOT NULL,
        payment_method TEXT NOT NULL,
        customer_name TEXT,
        customer_email TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )`);

    // Sale items table
    db.run(`CREATE TABLE IF NOT EXISTS sale_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        sale_id INTEGER NOT NULL,
        product_id INTEGER NOT NULL,
        quantity INTEGER NOT NULL,
        unit_price REAL NOT NULL,
        FOREIGN KEY (sale_id) REFERENCES sales (id),
        FOREIGN KEY (product_id) REFERENCES products (id)
    )`);

    // Categories table
    db.run(`CREATE TABLE IF NOT EXISTS categories (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE NOT NULL,
        description TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )`);

    // Insert default admin user
    const defaultPassword = bcrypt.hashSync('admin123', 10);
    db.run(`INSERT OR IGNORE INTO users (username, email, password, role) 
            VALUES ('admin', 'admin@store.com', ?, 'admin')`, [defaultPassword]);

    // Insert sample categories
    const categories = ['Electronics', 'Clothing', 'Books', 'Home & Garden', 'Sports', 'Beauty'];
    categories.forEach(category => {
        db.run(`INSERT OR IGNORE INTO categories (name) VALUES (?)`, [category]);
    });

    // Insert sample products
    const sampleProducts = [
        ['Laptop', 'High-performance laptop', 'Electronics', 999.99, 700.00, 50, 5, 'LAP001', '1234567890123'],
        ['T-Shirt', 'Cotton t-shirt', 'Clothing', 19.99, 8.00, 100, 20, 'TSH001', '2345678901234'],
        ['Novel', 'Bestselling novel', 'Books', 12.99, 6.00, 200, 10, 'BOK001', '3456789012345']
    ];

    sampleProducts.forEach(product => {
        db.run(`INSERT OR IGNORE INTO products (name, description, category, price, cost, stock_quantity, min_stock_level, sku, barcode) 
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)`, product);
    });
}

// Authentication middleware
const authenticateToken = (req, res, next) => {
    const authHeader = req.headers['authorization'];
    const token = authHeader && authHeader.split(' ')[1];

    if (!token) {
        return res.status(401).json({ error: 'Access token required' });
    }

    jwt.verify(token, JWT_SECRET, (err, user) => {
        if (err) {
            return res.status(403).json({ error: 'Invalid token' });
        }
        req.user = user;
        next();
    });
};

// Auth routes
app.post('/api/auth/login', (req, res) => {
    const { username, password } = req.body;

    db.get('SELECT * FROM users WHERE username = ?', [username], (err, user) => {
        if (err) {
            return res.status(500).json({ error: 'Database error' });
        }

        if (!user || !bcrypt.compareSync(password, user.password)) {
            return res.status(401).json({ error: 'Invalid credentials' });
        }

        const token = jwt.sign(
            { id: user.id, username: user.username, role: user.role },
            JWT_SECRET,
            { expiresIn: '24h' }
        );

        res.json({
            token,
            user: {
                id: user.id,
                username: user.username,
                email: user.email,
                role: user.role
            }
        });
    });
});

app.post('/api/auth/register', (req, res) => {
    const { username, email, password } = req.body;
    const hashedPassword = bcrypt.hashSync(password, 10);

    db.run('INSERT INTO users (username, email, password) VALUES (?, ?, ?)',
        [username, email, hashedPassword], function(err) {
            if (err) {
                return res.status(400).json({ error: 'Username or email already exists' });
            }

            const token = jwt.sign(
                { id: this.lastID, username, role: 'user' },
                JWT_SECRET,
                { expiresIn: '24h' }
            );

            res.status(201).json({
                token,
                user: { id: this.lastID, username, email, role: 'user' }
            });
        });
});

// Products routes
app.get('/api/products', authenticateToken, (req, res) => {
    const { category, search, low_stock } = req.query;
    let query = 'SELECT * FROM products WHERE 1=1';
    const params = [];

    if (category) {
        query += ' AND category = ?';
        params.push(category);
    }

    if (search) {
        query += ' AND (name LIKE ? OR description LIKE ? OR sku LIKE ?)';
        params.push(`%${search}%`, `%${search}%`, `%${search}%`);
    }

    if (low_stock === 'true') {
        query += ' AND stock_quantity <= min_stock_level';
    }

    query += ' ORDER BY created_at DESC';

    db.all(query, params, (err, products) => {
        if (err) {
            return res.status(500).json({ error: 'Database error' });
        }
        res.json(products);
    });
});

app.get('/api/products/:id', authenticateToken, (req, res) => {
    db.get('SELECT * FROM products WHERE id = ?', [req.params.id], (err, product) => {
        if (err) {
            return res.status(500).json({ error: 'Database error' });
        }
        if (!product) {
            return res.status(404).json({ error: 'Product not found' });
        }
        res.json(product);
    });
});

app.post('/api/products', authenticateToken, upload.single('image'), (req, res) => {
    const { name, description, category, price, cost, stock_quantity, min_stock_level, sku, barcode, supplier } = req.body;
    const image_url = req.file ? `/uploads/${req.file.filename}` : null;

    db.run(`INSERT INTO products (name, description, category, price, cost, stock_quantity, min_stock_level, sku, barcode, supplier, image_url)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`,
        [name, description, category, price, cost, stock_quantity, min_stock_level, sku, barcode, supplier, image_url],
        function(err) {
            if (err) {
                return res.status(400).json({ error: 'SKU already exists or invalid data' });
            }
            res.status(201).json({ id: this.lastID, message: 'Product created successfully' });
        });
});

app.put('/api/products/:id', authenticateToken, upload.single('image'), (req, res) => {
    const { name, description, category, price, cost, stock_quantity, min_stock_level, sku, barcode, supplier } = req.body;
    const image_url = req.file ? `/uploads/${req.file.filename}` : undefined;

    let query = `UPDATE products SET name = ?, description = ?, category = ?, price = ?, cost = ?, 
                 stock_quantity = ?, min_stock_level = ?, sku = ?, barcode = ?, supplier = ?, updated_at = CURRENT_TIMESTAMP`;
    let params = [name, description, category, price, cost, stock_quantity, min_stock_level, sku, barcode, supplier];

    if (image_url) {
        query += ', image_url = ?';
        params.push(image_url);
    }

    query += ' WHERE id = ?';
    params.push(req.params.id);

    db.run(query, params, function(err) {
        if (err) {
            return res.status(400).json({ error: 'SKU already exists or invalid data' });
        }
        if (this.changes === 0) {
            return res.status(404).json({ error: 'Product not found' });
        }
        res.json({ message: 'Product updated successfully' });
    });
});

app.delete('/api/products/:id', authenticateToken, (req, res) => {
    db.run('DELETE FROM products WHERE id = ?', [req.params.id], function(err) {
        if (err) {
            return res.status(500).json({ error: 'Database error' });
        }
        if (this.changes === 0) {
            return res.status(404).json({ error: 'Product not found' });
        }
        res.json({ message: 'Product deleted successfully' });
    });
});

// Categories routes
app.get('/api/categories', authenticateToken, (req, res) => {
    db.all('SELECT * FROM categories ORDER BY name', (err, categories) => {
        if (err) {
            return res.status(500).json({ error: 'Database error' });
        }
        res.json(categories);
    });
});

app.post('/api/categories', authenticateToken, (req, res) => {
    const { name, description } = req.body;
    db.run('INSERT INTO categories (name, description) VALUES (?, ?)',
        [name, description], function(err) {
            if (err) {
                return res.status(400).json({ error: 'Category already exists' });
            }
            res.status(201).json({ id: this.lastID, message: 'Category created successfully' });
        });
});

// Sales routes
app.get('/api/sales', authenticateToken, (req, res) => {
    const { start_date, end_date } = req.query;
    let query = `SELECT s.*, GROUP_CONCAT(p.name || ' (x' || si.quantity || ')') as items
                 FROM sales s
                 LEFT JOIN sale_items si ON s.id = si.sale_id
                 LEFT JOIN products p ON si.product_id = p.id
                 WHERE 1=1`;
    const params = [];

    if (start_date) {
        query += ' AND DATE(s.created_at) >= ?';
        params.push(start_date);
    }

    if (end_date) {
        query += ' AND DATE(s.created_at) <= ?';
        params.push(end_date);
    }

    query += ' GROUP BY s.id ORDER BY s.created_at DESC';

    db.all(query, params, (err, sales) => {
        if (err) {
            return res.status(500).json({ error: 'Database error' });
        }
        res.json(sales);
    });
});

app.post('/api/sales', authenticateToken, (req, res) => {
    const { items, payment_method, customer_name, customer_email } = req.body;
    
    let total_amount = 0;
    
    // Calculate total and validate stock
    const itemChecks = items.map(item => {
        return new Promise((resolve, reject) => {
            db.get('SELECT price, stock_quantity FROM products WHERE id = ?', [item.product_id], (err, product) => {
                if (err) reject(err);
                if (!product) reject(new Error('Product not found'));
                if (product.stock_quantity < item.quantity) {
                    reject(new Error(`Insufficient stock for product ID ${item.product_id}`));
                }
                total_amount += product.price * item.quantity;
                resolve({ ...item, unit_price: product.price });
            });
        });
    });

    Promise.all(itemChecks)
        .then(validatedItems => {
            // Create sale
            db.run('INSERT INTO sales (total_amount, payment_method, customer_name, customer_email) VALUES (?, ?, ?, ?)',
                [total_amount, payment_method, customer_name, customer_email], function(err) {
                    if (err) {
                        return res.status(500).json({ error: 'Failed to create sale' });
                    }

                    const saleId = this.lastID;

                    // Insert sale items and update stock
                    const insertPromises = validatedItems.map(item => {
                        return new Promise((resolve, reject) => {
                            // Insert sale item
                            db.run('INSERT INTO sale_items (sale_id, product_id, quantity, unit_price) VALUES (?, ?, ?, ?)',
                                [saleId, item.product_id, item.quantity, item.unit_price], (err) => {
                                    if (err) reject(err);
                                    
                                    // Update stock
                                    db.run('UPDATE products SET stock_quantity = stock_quantity - ? WHERE id = ?',
                                        [item.quantity, item.product_id], (err) => {
                                            if (err) reject(err);
                                            resolve();
                                        });
                                });
                        });
                    });

                    Promise.all(insertPromises)
                        .then(() => {
                            res.status(201).json({ id: saleId, total_amount, message: 'Sale completed successfully' });
                        })
                        .catch(err => {
                            res.status(500).json({ error: 'Failed to complete sale' });
                        });
                });
        })
        .catch(err => {
            res.status(400).json({ error: err.message });
        });
});

// Dashboard/Analytics routes
app.get('/api/dashboard/stats', authenticateToken, (req, res) => {
    const stats = {};

    // Get total products
    db.get('SELECT COUNT(*) as total FROM products', (err, result) => {
        if (err) return res.status(500).json({ error: 'Database error' });
        stats.totalProducts = result.total;

        // Get low stock products
        db.get('SELECT COUNT(*) as total FROM products WHERE stock_quantity <= min_stock_level', (err, result) => {
            if (err) return res.status(500).json({ error: 'Database error' });
            stats.lowStockProducts = result.total;

            // Get today's sales
            db.get('SELECT COUNT(*) as total, COALESCE(SUM(total_amount), 0) as revenue FROM sales WHERE DATE(created_at) = DATE("now")', (err, result) => {
                if (err) return res.status(500).json({ error: 'Database error' });
                stats.todaySales = result.total;
                stats.todayRevenue = result.revenue;

                // Get total inventory value
                db.get('SELECT COALESCE(SUM(price * stock_quantity), 0) as total FROM products', (err, result) => {
                    if (err) return res.status(500).json({ error: 'Database error' });
                    stats.inventoryValue = result.total;

                    res.json(stats);
                });
            });
        });
    });
});

// Serve static files from React app
if (process.env.NODE_ENV === 'production') {
    app.use(express.static(path.join(__dirname, 'client/build')));
    
    app.get('*', (req, res) => {
        res.sendFile(path.join(__dirname, 'client/build', 'index.html'));
    });
}

app.listen(PORT, () => {
    console.log(`Server running on port ${PORT}`);
});

// Graceful shutdown
process.on('SIGINT', () => {
    db.close((err) => {
        if (err) {
            console.error(err.message);
        }
        console.log('Database connection closed.');
        process.exit(0);
    });
});