import sqlite3

def connect_db():
    conn = sqlite3.connect('donatgo_uz.db')
    return conn

def init_db():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            balance INTEGER DEFAULT 0
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            package_id INTEGER,
            status TEXT,
            amount INTEGER
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT
        )
    ''')
    conn.commit()
    conn.close()

def get_user(user_id, username):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute('SELECT balance FROM users WHERE user_id = ?', (user_id,))
    row = cursor.fetchone()
    if not row:
        cursor.execute('INSERT OR IGNORE INTO users (user_id, username, balance) VALUES (?, ?, 0)', (user_id, username))
        conn.commit()
        balance = 0
    else:
        balance = row[0]
    conn.close()
    return {'balance': balance}

def get_balance(user_id):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute('SELECT balance FROM users WHERE user_id = ?', (user_id,))
    row = cursor.fetchone()
    conn.close()
    return row[0] if row else 0

def update_balance(user_id, amount):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute('UPDATE users SET balance = balance + ? WHERE user_id = ?', (amount, user_id))
    conn.commit()
    conn.close()

def get_orders(user_id):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM orders WHERE user_id = ?', (user_id,))
    rows = cursor.fetchall()
    conn.close()
    return rows
    
def update_card_info(card_number, card_holder):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute('INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)', ('card_number', card_number))
    cursor.execute('INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)', ('card_holder', card_holder))
    conn.commit()
    conn.close()
    
def add_order(user_id, package_id, amount, status='pending'):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute('INSERT INTO orders (user_id, package_id, status, amount) VALUES (?, ?, ?, ?)', (user_id, package_id, status, amount))
    conn.commit()
    order_id = cursor.lastrowid
    conn.close()
    return order_id

def update_package_price(package_id, new_price):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute('UPDATE packages SET price = ? WHERE id = ?', (new_price, package_id))

    conn.commit()
    conn.close()

def get_packages():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute('SELECT id, name, price, image_url FROM packages')
    rows = cursor.fetchall()
    conn.close()
    return rows

    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute('INSERT INTO promo_usage (user_id, code) VALUES (?, ?)', (user_id, code))
    conn.commit()
    conn.close()

def add_promo_use(user_id,code)
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute('INSERT INTO promo_usage (user_id, code) VALUES (?, ?)', (user_id, code))
    conn.commit()
    conn.close()
