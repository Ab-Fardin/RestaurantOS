"""
RestaurantOS - Integrated Flask Server
Combines best of 2nd_draft with RestaurantOS PRD features
Single operator restaurant management system
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import sqlite3
from datetime import datetime, timedelta, timezone
from functools import wraps
import json
import uuid
import socket
import time
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
import csv

# Initialize Flask app
app = Flask(__name__, static_folder='public', static_url_path='/public')
CORS(app)

# Database path
DB_PATH = 'restaurant.db'
RECEIPTS_DIR = 'data/receipts'
CSV_DIR = 'data/csv'

# Ensure directories exist
os.makedirs(RECEIPTS_DIR, exist_ok=True)
os.makedirs(CSV_DIR, exist_ok=True)

# ============================================================================
# DATABASE INITIALIZATION
# ============================================================================

def init_db():
    """Initialize database with all tables"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # Orders table
    c.execute('''CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_number TEXT UNIQUE,
        order_type TEXT,  -- 'dine_in', 'parcel', 'phone'
        takeaway_source TEXT DEFAULT 'walk_in',  -- 'walk_in', 'foodpanda', 'foodi' (for parcel orders)
        table_number INTEGER,
        customer_name TEXT,
        phone_number TEXT,
        items TEXT,  -- JSON array of items
        subtotal REAL,
        discount_percentage REAL DEFAULT 0,
        discount_reason TEXT,
        tax_amount REAL,
        service_charge REAL DEFAULT 0,
        total_amount REAL,
        status TEXT DEFAULT 'placed',  -- placed, in_progress, ready, completed, cancelled
        notes TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        completed_at DATETIME,
        cancelled_reason TEXT
    )''')
    
    # Add takeaway_source column if it doesn't exist (for existing databases)
    try:
        c.execute('ALTER TABLE orders ADD COLUMN takeaway_source TEXT DEFAULT "walk_in"')
    except:
        pass  # Column already exists
    
    # Payments table
    c.execute('''CREATE TABLE IF NOT EXISTS payments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id INTEGER,
        payment_method TEXT,  -- 'cash', 'card', 'bkash', 'nagad'
        amount REAL,
        transaction_id TEXT,
        is_successful BOOLEAN DEFAULT 1,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(order_id) REFERENCES orders(id)
    )''')
    
    # Receipts table
    c.execute('''CREATE TABLE IF NOT EXISTS receipts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id INTEGER,
        receipt_number TEXT UNIQUE,
        pdf_path TEXT,
        pdf_token TEXT UNIQUE,
        is_printed BOOLEAN DEFAULT 0,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(order_id) REFERENCES orders(id)
    )''')
    
    # Menu items table
    c.execute('''CREATE TABLE IF NOT EXISTS menu_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE,
        description TEXT,
        section TEXT,  -- 'section1' or 'section2'
        category TEXT,  -- Starters, Mains, Dessert, Beverages, Coffee
        price REAL,
        is_veg BOOLEAN DEFAULT 0,
        is_spicy BOOLEAN DEFAULT 0,
        is_popular BOOLEAN DEFAULT 0,
        is_new BOOLEAN DEFAULT 0,
        is_available BOOLEAN DEFAULT 1,
        image_path TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )''')
    
    # Daily reports table
    c.execute('''CREATE TABLE IF NOT EXISTS daily_reports (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        report_date DATE UNIQUE,
        total_orders INTEGER DEFAULT 0,
        total_revenue REAL DEFAULT 0,
        dine_in_orders INTEGER DEFAULT 0,
        parcel_orders INTEGER DEFAULT 0,
        phone_orders INTEGER DEFAULT 0,
        cash_revenue REAL DEFAULT 0,
        card_revenue REAL DEFAULT 0,
        bkash_revenue REAL DEFAULT 0,
        nagad_revenue REAL DEFAULT 0,
        discount_total REAL DEFAULT 0,
        tax_collected REAL DEFAULT 0,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )''')
    
    # Audit logs table  
    c.execute('''CREATE TABLE IF NOT EXISTS audit_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id INTEGER,
        action TEXT,
        old_value TEXT,
        new_value TEXT,
        operator_note TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(order_id) REFERENCES orders(id)
    )''')
    
    conn.commit()
    conn.close()

# Initialize database on startup
init_db()

# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def generate_order_number():
    """Generate unique order number"""
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    random_part = str(uuid.uuid4())[:6].upper()
    return f"ORD-{timestamp}-{random_part}"

def get_db_connection():
    """Get database connection with timeout to prevent locking issues"""
    conn = sqlite3.connect(DB_PATH, timeout=10.0)  # 10 second timeout for locks
    conn.row_factory = sqlite3.Row
    return conn

def convert_utc_to_local(utc_time_str):
    """Convert UTC timestamp from database to local time string"""
    if not utc_time_str:
        return None
    try:
        # Parse the UTC timestamp from SQLite (format: YYYY-MM-DD HH:MM:SS)
        utc_dt = datetime.strptime(utc_time_str, "%Y-%m-%d %H:%M:%S")
        
        # Get local timezone offset - time.timezone is negative, so we need to handle it correctly
        # If daylight saving time is active, use altzone, otherwise use timezone
        if time.daylight:
            offset_seconds = time.altzone if time.localtime().tm_isdst else time.timezone
        else:
            offset_seconds = time.timezone
        
        # Create timezoned datetime objects for proper conversion
        utc_dt_aware = utc_dt.replace(tzinfo=timezone.utc)
        # Convert to local time
        local_dt = utc_dt_aware.astimezone()
        
        return local_dt.isoformat()
    except Exception as e:
        print(f"Error converting timestamp {utc_time_str}: {e}")
        return utc_time_str

def log_audit(order_id, action, old_value=None, new_value=None, operator_note=None, conn=None):
    """Log audit action with optional connection parameter"""
    close_conn = False
    if conn is None:
        conn = get_db_connection()
        close_conn = True
    
    try:
        c = conn.cursor()
        c.execute('''INSERT INTO audit_logs 
                     (order_id, action, old_value, new_value, operator_note)
                     VALUES (?, ?, ?, ?, ?)''',
                  (order_id, action, old_value, new_value, operator_note))
        conn.commit()
    finally:
        if close_conn:
            conn.close()

def calculate_totals(subtotal, discount_percentage=0, tax_rate=0.05, service_charge=0):
    """Calculate tax, discount, and total"""
    discount_amount = subtotal * (discount_percentage / 100) if discount_percentage > 0 else 0
    subtotal_after_discount = subtotal - discount_amount
    tax = subtotal_after_discount * tax_rate
    total = subtotal_after_discount + tax + service_charge
    return {
        'subtotal': subtotal,
        'discount_amount': discount_amount,
        'tax_amount': tax,
        'service_charge': service_charge,
        'total_amount': total
    }

def export_daily_csv(date_str=None):
    """Export daily history to CSV file"""
    try:
        if date_str is None:
            date_str = datetime.now().strftime('%Y-%m-%d')
        
        conn = get_db_connection()
        c = conn.cursor()
        
        # Get completed and cancelled orders for the date
        c.execute('''SELECT o.id, o.order_number, o.order_type, o.items, o.total_amount, 
                            o.status, o.created_at,
                            GROUP_CONCAT(p.payment_method, ', ') as payment_method
                     FROM orders o
                     LEFT JOIN payments p ON p.order_id = o.id
                     WHERE DATE(o.created_at) = ?
                     AND o.status IN ('completed', 'cancelled')
                     GROUP BY o.id
                     ORDER BY o.created_at DESC''', (date_str,))
        
        rows = c.fetchall()
        conn.close()
        
        # Create CSV file
        csv_filename = f"{CSV_DIR}/daily_history_{date_str}.csv"
        with open(csv_filename, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['Order ID', 'Order #', 'Type', 'Items', 'Payment Method', 'Amount (৳)', 'Status', 'Time']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            
            writer.writeheader()
            for row in rows:
                try:
                    items_list = json.loads(row['items'])
                    items_str = ', '.join([f"{item['name']} x{item['quantity']}" for item in items_list])
                except:
                    items_str = ''
                
                # Convert time to local
                created_at = convert_utc_to_local(row['created_at'])
                
                writer.writerow({
                    'Order ID': row['id'],
                    'Order #': row['order_number'],
                    'Type': row['order_type'].upper(),
                    'Items': items_str,
                    'Payment Method': row['payment_method'] or 'N/A',
                    'Amount (৳)': f"{row['total_amount']:.0f}",
                    'Status': row['status'].upper(),
                    'Time': created_at
                })
        
        print(f"[CSV Export] Successfully exported {len(rows)} orders to {csv_filename}")
        return csv_filename
    
    except Exception as e:
        print(f"[CSV Export] Error: {str(e)}")
        return None

def update_order_csv_on_complete(order_id):
    """Update CSV when order is marked as complete - called from update_order_status"""
    try:
        conn = get_db_connection()
        c = conn.cursor()
        
        # Get the order to find its date
        c.execute('SELECT created_at FROM orders WHERE id = ?', (order_id,))
        result = c.fetchone()
        conn.close()
        
        if result:
            # Extract date and regenerate that day's CSV
            created_at_str = result['created_at']
            date_str = created_at_str.split(' ')[0]  # Extract YYYY-MM-DD
            export_daily_csv(date_str)
    
    except Exception as e:
        print(f"[CSV Update on Complete] Error: {str(e)}")

# ============================================================================
# STATIC FILES & MAIN ROUTES
# ============================================================================

@app.route('/')
def serve_welcome():
    """Serve customer ordering menu directly - main entry point"""
    return send_from_directory('.', 'View/index.html')

@app.route('/menu')
def serve_menu():
    """Serve customer menu page (phone/WiFi)"""
    return send_from_directory('.', 'View/index.html')

@app.route('/phone')
def serve_phone():
    """Serve customer menu for phone WiFi ordering"""
    return send_from_directory('.', 'View/index.html')

@app.route('/customer')
def serve_customer():
    """Serve customer menu page"""
    return send_from_directory('.', 'View/index.html')

@app.route('/wifi')
def serve_wifi_access():
    """Serve WiFi ordering instruction page with QR code"""
    return send_from_directory('.', 'View/wifi-order.html')

@app.route('/View/index.html')
def serve_menu_direct():
    """Direct access to customer menu"""
    return send_from_directory('.', 'View/index.html')

@app.route('/View/cart.html')
def serve_cart_direct():
    """Direct access to cart - for customers"""
    return send_from_directory('.', 'View/cart.html')

@app.route('/View/order_success.html')
def serve_order_success_direct():
    """Direct access to order success page - for customers"""
    return send_from_directory('.', 'View/order_success.html')

@app.route('/cart.html')
def serve_cart():
    """Serve cart page - for customers"""
    return send_from_directory('.', 'View/cart.html')

@app.route('/order_success.html')
def serve_order_success():
    """Serve order success/tracking page - for customers"""
    return send_from_directory('.', 'View/order_success.html')

@app.route('/staff-portal')
def serve_staff_portal():
    """Staff-only access point - Host/Operator Dashboard"""
    return send_from_directory('.', 'View/host.html')

@app.route('/public/<path:path>')
def serve_public(path):
    """Serve static files from public directory"""
    return send_from_directory('public', path)

def get_local_ip():
    """Get local network IP address"""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "192.168.x.x"

@app.route('/network-access', methods=['GET'])
def network_access():
    """Provide network access information for customers"""
    local_ip = get_local_ip()
    return jsonify({
        "customer_url": f"http://{local_ip}:5000/customer",
        "menu_url": f"http://{local_ip}:5000/menu",
        "phone_url": f"http://{local_ip}:5000/phone",
        "local_ip": local_ip,
        "port": 5000
    })

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({"status": "healthy"}), 200

# ============================================================================
# MENU ENDPOINTS
# ============================================================================

@app.route('/api/menu', methods=['GET'])
def get_menu():
    """Get menu by sections"""
    try:
        conn = get_db_connection()
        c = conn.cursor()
        
        # Get section 1 items (Starters, Mains, Dessert)
        c.execute('''SELECT * FROM menu_items 
                     WHERE section = 'section1' AND is_available = 1 
                     ORDER BY category, name''')
        section1_items = [dict(row) for row in c.fetchall()]
        
        # Get section 2 items (Beverages, Coffee)
        c.execute('''SELECT * FROM menu_items 
                     WHERE section = 'section2' AND is_available = 1 
                     ORDER BY category, name''')
        section2_items = [dict(row) for row in c.fetchall()]
        
        conn.close()
        
        return jsonify({
            "section1": {
                "name": "Starters, Mains, Dessert",
                "items": section1_items
            },
            "section2": {
                "name": "Beverages, Coffee",
                "items": section2_items
            }
        }), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/menu/items', methods=['POST'])
def add_menu_item():
    """Add new menu item"""
    try:
        data = request.json
        conn = get_db_connection()
        c = conn.cursor()
        
        c.execute('''INSERT INTO menu_items 
                     (name, description, section, category, price, 
                      is_veg, is_spicy, is_popular, is_new, is_available)
                     VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                  (data.get('name'), data.get('description'), 
                   data.get('section'), data.get('category'), 
                   data.get('price'), data.get('is_veg', 0),
                   data.get('is_spicy', 0), data.get('is_popular', 0),
                   data.get('is_new', 0), 1))
        
        conn.commit()
        conn.close()
        
        return jsonify({"message": "Menu item added"}), 201
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ============================================================================
# ORDER ENDPOINTS
# ============================================================================

@app.route('/api/orders', methods=['GET'])
def get_orders():
    """Get all active orders"""
    try:
        conn = get_db_connection()
        c = conn.cursor()
        
        # Get all orders including their status
        c.execute('''SELECT * FROM orders 
                     WHERE status IN ('placed', 'in_progress', 'ready')
                     ORDER BY created_at DESC''')
        
        rows = c.fetchall()
        print(f"[API /api/orders] Found {len(rows)} active orders")
        
        orders = []
        for row in rows:
            order = dict(row)
            try:
                order['items'] = json.loads(order['items'])
            except (json.JSONDecodeError, TypeError) as e:
                print(f"[API /api/orders] Error parsing items for order {order.get('id')}: {e}")
                order['items'] = []
            
            # Convert created_at from UTC to local time for display
            if order.get('created_at'):
                order['created_at'] = convert_utc_to_local(order['created_at'])
            
            # Convert completed_at if it exists
            if order.get('completed_at'):
                order['completed_at'] = convert_utc_to_local(order['completed_at'])
            
            orders.append(order)
        
        conn.close()
        print(f"[API /api/orders] Returning {len(orders)} orders with details")
        return jsonify(orders), 200
    
    except Exception as e:
        print(f"[API /api/orders] ERROR: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/debug/all-orders', methods=['GET'])
def debug_all_orders():
    """DEBUG ENDPOINT: Get ALL orders regardless of status"""
    try:
        conn = get_db_connection()
        c = conn.cursor()
        
        # Get ALL orders
        c.execute('''SELECT id, order_number, order_type, status, total_amount, created_at FROM orders ORDER BY created_at DESC''')
        
        rows = c.fetchall()
        print(f"[DEBUG] Total orders in database: {len(rows)}")
        
        orders = []
        for row in rows:
            orders.append(dict(row))
            print(f"[DEBUG] Order: {dict(row)}")
        
        conn.close()
        return jsonify({
            "total_count": len(orders),
            "orders": orders
        }), 200
    
    except Exception as e:
        print(f"[DEBUG] ERROR: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/orders/<int:order_id>', methods=['GET'])
def get_order(order_id):
    """Get specific order"""
    try:
        conn = get_db_connection()
        c = conn.cursor()
        
        c.execute('SELECT * FROM orders WHERE id = ?', (order_id,))
        row = c.fetchone()
        conn.close()
        
        if row:
            order = dict(row)
            order['items'] = json.loads(order['items'])
            return jsonify(order), 200
        
        return jsonify({"error": "Order not found"}), 404
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/orders/history/all', methods=['GET'])
def get_order_history():
    """Get all completed and cancelled orders for today"""
    try:
        # Use UTC date for consistency with database timestamps
        today = datetime.utcnow().strftime('%Y-%m-%d')
        
        conn = get_db_connection()
        c = conn.cursor()
        
        # Get completed and cancelled orders from TODAY ONLY with payment info
        c.execute('''SELECT o.*, 
                            GROUP_CONCAT(p.payment_method, ', ') as payment_method
                     FROM orders o
                     LEFT JOIN payments p ON p.order_id = o.id
                     WHERE o.status IN ('completed', 'cancelled')
                     AND DATE(o.created_at) = ?
                     GROUP BY o.id
                     ORDER BY o.created_at DESC
                     LIMIT 100''', (today,))
        
        rows = c.fetchall()
        print(f"[API /api/orders/history/all] Found {len(rows)} completed/cancelled orders for {today}")
        
        orders = []
        for row in rows:
            order = dict(row)
            try:
                order['items'] = json.loads(order['items'])
            except (json.JSONDecodeError, TypeError) as e:
                print(f"[API /api/orders/history/all] Error parsing items for order {order.get('id')}: {e}")
                order['items'] = []
            
            # Convert created_at from UTC to local time for display
            if order.get('created_at'):
                order['created_at'] = convert_utc_to_local(order['created_at'])
            
            # Convert completed_at if it exists
            if order.get('completed_at'):
                order['completed_at'] = convert_utc_to_local(order['completed_at'])
            
            orders.append(order)
        
        conn.close()
        print(f"[API /api/orders/history/all] Returning {len(orders)} orders")
        return jsonify(orders), 200
    
    except Exception as e:
        print(f"[API /api/orders/history/all] ERROR: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/orders', methods=['POST'])
def place_order():
    """Place new order (dine-in, parcel, or phone)"""
    try:
        data = request.json
        print(f"[API POST /api/orders] Received order data: {data}")
        
        # Validate required fields
        if not data.get('items'):
            print("[API POST /api/orders] ERROR: No items in order")
            return jsonify({"error": "No items in order"}), 400
        
        order_type = data.get('order_type', 'parcel')  # default to parcel
        takeaway_source = data.get('takeaway_source', 'walk_in')  # default to walk_in for parcel orders
        
        # Calculate totals
        subtotal = sum(item.get('quantity', 1) * item.get('price', 0) 
                      for item in data.get('items', []))
        
        totals = calculate_totals(subtotal)
        
        # Generate order number
        order_number = generate_order_number()
        print(f"[API POST /api/orders] Generated order number: {order_number}")
        
        conn = None
        try:
            conn = get_db_connection()
            c = conn.cursor()
            
            # Insert order
            c.execute('''INSERT INTO orders 
                         (order_number, order_type, takeaway_source, table_number, customer_name, 
                          phone_number, items, subtotal, tax_amount, total_amount, 
                          status, notes)
                         VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                      (order_number, order_type, takeaway_source,
                       data.get('table_number'), data.get('customer_name'),
                       data.get('phone_number'), json.dumps(data.get('items', [])),
                       totals['subtotal'], totals['tax_amount'], 
                       totals['total_amount'], 'placed',
                       data.get('notes')))
            
            order_id = c.lastrowid
            print(f"[API POST /api/orders] Order inserted with ID: {order_id}")
            
            # If payment method is provided (phone orders), record it immediately
            payment_method = data.get('payment_method')
            if payment_method:
                c.execute('''INSERT INTO payments 
                             (order_id, payment_method, amount, is_successful)
                             VALUES (?, ?, ?, 1)''',
                          (order_id, payment_method, totals['total_amount']))
                print(f"[API POST /api/orders] Payment method recorded: {payment_method}")
            
            # Log audit using same connection
            log_audit(order_id, 'ORDER_PLACED', new_value=order_number, conn=conn)
            
            conn.commit()
            print(f"[API POST /api/orders] Order {order_number} committed to database")
        finally:
            if conn:
                conn.close()
        
        return jsonify({
            "message": "Order placed successfully",
            "order_id": order_id,
            "order_number": order_number,
            "order_type": order_type,
            "total_amount": totals['total_amount']
        }), 201
    
    except Exception as e:
        return jsonify({"error": f"Failed to place order: {str(e)}"}), 500

@app.route('/api/orders/<int:order_id>/status', methods=['PATCH'])
def update_order_status(order_id):
    """Update order status"""
    try:
        data = request.json
        new_status = data.get('status')
        
        if new_status not in ['placed', 'in_progress', 'ready', 'completed', 'cancelled']:
            return jsonify({"error": "Invalid status"}), 400
        
        conn = None
        try:
            conn = get_db_connection()
            c = conn.cursor()
            
            # Get current status for audit
            c.execute('SELECT status FROM orders WHERE id = ?', (order_id,))
            result = c.fetchone()
            
            if not result:
                return jsonify({"error": "Order not found"}), 404
            
            old_status = result['status']
            
            # Update status
            if new_status == 'completed':
                c.execute('''UPDATE orders SET status = ?, completed_at = ? WHERE id = ?''',
                         (new_status, datetime.now(), order_id))
            else:
                c.execute('UPDATE orders SET status = ? WHERE id = ?', (new_status, order_id))
            
            # Log audit using same connection
            log_audit(order_id, 'STATUS_UPDATED', old_status, new_status, conn=conn)
            
            conn.commit()
        finally:
            if conn:
                conn.close()
        
        # Update CSV when order is completed
        if new_status == 'completed':
            update_order_csv_on_complete(order_id)
        
        return jsonify({"message": f"Order updated to {new_status}"}), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/orders/<int:order_id>/discount', methods=['PATCH'])
def apply_discount(order_id):
    """Apply discount to order"""
    try:
        data = request.json
        discount_percentage = data.get('discount_percentage', 0)
        discount_reason = data.get('discount_reason', '')
        
        conn = None
        try:
            conn = get_db_connection()
            c = conn.cursor()
            
            # Get order
            c.execute('SELECT subtotal FROM orders WHERE id = ?', (order_id,))
            result = c.fetchone()
            
            if not result:
                return jsonify({"error": "Order not found"}), 404
            
            # Recalculate totals with discount
            subtotal = result['subtotal']
            totals = calculate_totals(subtotal, discount_percentage)
            
            # Update order
            c.execute('''UPDATE orders 
                         SET discount_percentage = ?, discount_reason = ?, total_amount = ?
                         WHERE id = ?''',
                      (discount_percentage, discount_reason, totals['total_amount'], order_id))
            
            # Log audit using same connection
            log_audit(order_id, 'DISCOUNT_APPLIED', new_value=f"{discount_percentage}% - {discount_reason}", conn=conn)
            
            conn.commit()
        finally:
            if conn:
                conn.close()
        
        return jsonify({
            "message": "Discount applied",
            "discount_amount": totals['discount_amount'],
            "new_total": totals['total_amount']
        }), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/orders/<int:order_id>/cancel', methods=['POST'])
def cancel_order(order_id):
    """Cancel order"""
    try:
        data = request.json
        reason = data.get('reason', 'No reason provided')
        
        conn = None
        try:
            conn = get_db_connection()
            c = conn.cursor()
            
            c.execute('''UPDATE orders SET status = 'cancelled', cancelled_reason = ? WHERE id = ?''',
                     (reason, order_id))
            
            log_audit(order_id, 'ORDER_CANCELLED', new_value=reason, conn=conn)
            
            conn.commit()
        finally:
            if conn:
                conn.close()
        
        return jsonify({"message": "Order cancelled"}), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/orders/<int:order_id>/delete', methods=['DELETE'])
def delete_order(order_id):
    """Delete order (admin only)"""
    try:
        conn = get_db_connection()
        c = conn.cursor()
        
        c.execute('DELETE FROM orders WHERE id = ?', (order_id,))
        
        conn.commit()
        conn.close()
        
        return jsonify({"message": "Order deleted"}), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ============================================================================
# PAYMENT ENDPOINTS
# ============================================================================

@app.route('/api/payments', methods=['POST'])
def record_payment():
    """Record payment for order"""
    try:
        data = request.json
        order_id = data.get('order_id')
        payment_method = data.get('payment_method')  # cash, card, bkash, nagad
        amount = data.get('amount')
        transaction_id = data.get('transaction_id', '')
        
        if payment_method not in ['cash', 'card', 'bkash', 'nagad']:
            return jsonify({"error": "Invalid payment method"}), 400
        
        conn = None
        try:
            conn = get_db_connection()
            c = conn.cursor()
            
            # Insert payment
            c.execute('''INSERT INTO payments 
                         (order_id, payment_method, amount, transaction_id, is_successful)
                         VALUES (?, ?, ?, ?, 1)''',
                      (order_id, payment_method, amount, transaction_id))
            
            # Note: DO NOT mark order as completed here
            # Order stays in 'placed' status until staff marks it as 'in_progress'
            
            log_audit(order_id, 'PAYMENT_RECORDED', 
                     new_value=f"{payment_method}: {amount}", conn=conn)
            
            conn.commit()
        finally:
            if conn:
                conn.close()
        
        return jsonify({"message": "Payment recorded"}), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ============================================================================
# RECEIPT ENDPOINTS
# ============================================================================

@app.route('/api/receipts/<int:order_id>/generate-pdf', methods=['POST'])
def generate_pdf_receipt(order_id):
    """Generate PDF receipt"""
    try:
        conn = get_db_connection()
        c = conn.cursor()
        
        c.execute('SELECT * FROM orders WHERE id = ?', (order_id,))
        order = c.fetchone()
        
        if not order:
            return jsonify({"error": "Order not found"}), 404
        
        # Generate PDF
        receipt_number = f"RCP-{order['order_number']}"
        pdf_token = str(uuid.uuid4())[:8].upper()
        pdf_filename = f"{RECEIPTS_DIR}/receipt_{order_id}_{pdf_token}.pdf"
        
        doc = SimpleDocTemplate(pdf_filename, pagesize=letter)
        story = []
        styles = getSampleStyleSheet()
        
        # Title
        title = Paragraph(f"<b>Receipt - {receipt_number}</b>", styles['Title'])
        story.append(title)
        story.append(Spacer(1, 12))
        
        # Order details
        details = f"""
        Order #: {order['order_number']}<br/>
        Type: {order['order_type']}<br/>
        Table: {order['table_number'] or 'N/A'}<br/>
        Time: {order['created_at']}<br/>
        """
        story.append(Paragraph(details, styles['Normal']))
        story.append(Spacer(1, 12))
        
        # Items
        items = json.loads(order['items'])
        items_data = [['Item', 'Qty', 'Price', 'Total']]
        for item in items:
            items_data.append([
                item.get('name', ''),
                str(item.get('quantity', 1)),
                f"৳{item.get('price', 0):.0f}",
                f"৳{item.get('quantity', 1) * item.get('price', 0):.0f}"
            ])
        
        table = Table(items_data)
        table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(table)
        story.append(Spacer(1, 12))
        
        # Totals
        totals_text = f"""
        Subtotal: ৳{order['subtotal']:.2f}<br/>
        Tax (5%): ৳{order['tax_amount']:.2f}<br/>
        <b>Total: ৳{order['total_amount']:.2f}</b>
        """
        story.append(Paragraph(totals_text, styles['Normal']))
        
        doc.build(story)
        
        # Save receipt record
        c.execute('''INSERT INTO receipts (order_id, receipt_number, pdf_path, pdf_token)
                     VALUES (?, ?, ?, ?)''',
                  (order_id, receipt_number, pdf_filename, pdf_token))
        
        conn.commit()
        conn.close()
        
        return jsonify({
            "message": "Receipt generated",
            "pdf_token": pdf_token,
            "download_url": f"/api/receipts/download/{pdf_token}"
        }), 201
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/receipts/download/<pdf_token>', methods=['GET'])
def download_receipt(pdf_token):
    """Download PDF receipt by token"""
    try:
        conn = get_db_connection()
        c = conn.cursor()
        
        c.execute('SELECT pdf_path FROM receipts WHERE pdf_token = ?', (pdf_token,))
        result = c.fetchone()
        conn.close()
        
        if not result:
            return jsonify({"error": "Receipt not found"}), 404
        
        return send_from_directory('.', result['pdf_path'])
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ============================================================================
# REPORTING ENDPOINTS
# ============================================================================

@app.route('/api/reports/daily', methods=['GET'])
def get_daily_report():
    """Get daily sales report"""
    try:
        # Use UTC date for consistency with database timestamps
        today = datetime.utcnow().strftime('%Y-%m-%d')
        
        conn = get_db_connection()
        c = conn.cursor()
        
        # Get orders for today
        c.execute('''SELECT * FROM orders 
                     WHERE DATE(created_at) = ? AND status = 'completed'
                     ORDER BY created_at''', (today,))
        
        orders = [dict(row) for row in c.fetchall()]
        
        # Calculate totals
        total_orders = len(orders)
        total_revenue = sum(order['total_amount'] for order in orders)
        
        # Count by order type
        dine_in_orders = sum(1 for o in orders if o['order_type'] == 'dine_in')
        parcel_orders = sum(1 for o in orders if o['order_type'] == 'parcel')
        phone_orders = sum(1 for o in orders if o['order_type'] == 'phone')
        
        # Revenue by order type
        dine_in_revenue = sum(o['total_amount'] for o in orders if o['order_type'] == 'dine_in')
        parcel_revenue = sum(o['total_amount'] for o in orders if o['order_type'] == 'parcel')
        phone_revenue = sum(o['total_amount'] for o in orders if o['order_type'] == 'phone')
        
        # Breakdown of parcel orders by delivery source
        foodpanda_orders = sum(1 for o in orders if o['order_type'] == 'parcel' and 
                               (o.get('takeaway_source') or 'walk_in').lower() == 'foodpanda')
        foodi_orders = sum(1 for o in orders if o['order_type'] == 'parcel' and 
                          (o.get('takeaway_source') or 'walk_in').lower() == 'foodi')
        walkin_orders = sum(1 for o in orders if o['order_type'] == 'parcel' and 
                           (o.get('takeaway_source') or 'walk_in').lower() == 'walk_in')
        
        # Revenue by delivery source
        foodpanda_revenue = sum(o['total_amount'] for o in orders if o['order_type'] == 'parcel' and 
                               (o.get('takeaway_source') or 'walk_in').lower() == 'foodpanda')
        foodi_revenue = sum(o['total_amount'] for o in orders if o['order_type'] == 'parcel' and 
                           (o.get('takeaway_source') or 'walk_in').lower() == 'foodi')
        walkin_revenue = sum(o['total_amount'] for o in orders if o['order_type'] == 'parcel' and 
                            (o.get('takeaway_source') or 'walk_in').lower() == 'walk_in')
        
        # Get payment breakdown with revenue by payment method
        c.execute('''SELECT p.payment_method, SUM(p.amount) as total
                     FROM payments p
                     JOIN orders o ON p.order_id = o.id
                     WHERE DATE(o.created_at) = ? AND o.status = 'completed'
                     GROUP BY p.payment_method''', (today,))
        
        payment_rows = c.fetchall()
        payment_breakdown = {}
        for row in payment_rows:
            method = row['payment_method'] if row['payment_method'] else 'unknown'
            total = row['total'] if row['total'] is not None else 0
            payment_breakdown[method] = total
        
        # Extract specific payment methods
        cash_revenue = payment_breakdown.get('cash', 0) or 0
        card_revenue = payment_breakdown.get('card', 0) or 0
        bkash_revenue = payment_breakdown.get('bkash', 0) or 0
        nagad_revenue = payment_breakdown.get('nagad', 0) or 0
        
        # E-Cash Received combines bKash and Nagad (need to cash out)
        e_cash_received = bkash_revenue + nagad_revenue
        
        # Get tax total
        tax_total = sum(order.get('tax_amount', 0) or 0 for order in orders)
        
        # Get discount total
        discount_total = 0
        for order in orders:
            if order.get('discount_percentage'):
                discount_pct = order['discount_percentage'] or 0
                subtotal = order.get('subtotal', 0) or 0
                discount_total += (subtotal * discount_pct / 100)
        
        conn.close()
        
        return jsonify({
            "date": today,
            "total_orders": total_orders,
            "total_revenue": total_revenue,
            "dine_in_orders": dine_in_orders,
            "dine_in_revenue": dine_in_revenue,
            "parcel_orders": parcel_orders,
            "parcel_revenue": parcel_revenue,
            "phone_orders": phone_orders,
            "phone_revenue": phone_revenue,
            "foodpanda_orders": foodpanda_orders,
            "foodpanda_revenue": foodpanda_revenue,
            "foodi_orders": foodi_orders,
            "foodi_revenue": foodi_revenue,
            "walkin_orders": walkin_orders,
            "walkin_revenue": walkin_revenue,
            "cash_revenue": cash_revenue,
            "card_revenue": card_revenue,
            "bkash_revenue": bkash_revenue,
            "nagad_revenue": nagad_revenue,
            "e_cash_received": e_cash_received,
            "tax_collected": tax_total,
            "discount_total": discount_total,
            "orders": orders
        }), 200
    
    except Exception as e:
        print(f"[API /api/reports/daily] ERROR: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/reports/weekly', methods=['GET'])
def get_weekly_report():
    """Get weekly sales report (last 7 days)"""
    try:
        end_date = datetime.now()
        start_date = end_date - timedelta(days=7)
        
        conn = get_db_connection()
        c = conn.cursor()
        
        c.execute('''SELECT DATE(created_at) as date, 
                     COUNT(*) as orders, 
                     SUM(total_amount) as revenue
                     FROM orders 
                     WHERE status = 'completed' AND created_at >= ?
                     GROUP BY DATE(created_at)
                     ORDER BY date''', (start_date,))
        
        daily_data = [dict(row) for row in c.fetchall()]
        conn.close()
        
        total_revenue = sum(day['revenue'] for day in daily_data)
        total_orders = sum(day['orders'] for day in daily_data)
        
        return jsonify({
            "period": f"{start_date.date()} to {end_date.date()}",
            "total_orders": total_orders,
            "total_revenue": total_revenue,
            "daily_breakdown": daily_data
        }), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/reports/items-performance', methods=['GET'])
def get_item_performance():
    """Get item performance report"""
    try:
        conn = get_db_connection()
        c = conn.cursor()
        
        c.execute('''SELECT * FROM orders WHERE status = 'completed' ''')
        orders = [dict(row) for row in c.fetchall()]
        
        # Calculate item statistics
        item_stats = {}
        for order in orders:
            items = json.loads(order['items'])
            for item in items:
                name = item.get('name', 'Unknown')
                quantity = item.get('quantity', 1)
                price = item.get('price', 0)
                
                if name not in item_stats:
                    item_stats[name] = {
                        'name': name,
                        'units_sold': 0,
                        'revenue': 0,
                        'orders': 0
                    }
                
                item_stats[name]['units_sold'] += quantity
                item_stats[name]['revenue'] += quantity * price
                item_stats[name]['orders'] += 1
        
        conn.close()
        
        # Sort by revenue
        sorted_items = sorted(item_stats.values(), 
                            key=lambda x: x['revenue'], 
                            reverse=True)
        
        return jsonify({
            "total_items": len(sorted_items),
            "items": sorted_items
        }), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/reports/monthly', methods=['GET'])
def get_monthly_report():
    """Get monthly revenue report with daily breakdown"""
    try:
        # Get first day of current month (using local time for month reference)
        now = datetime.now()
        first_day_local = now.replace(day=1)
        
        conn = get_db_connection()
        c = conn.cursor()
        
        # Get all completed orders for the month (using UTC consistently)
        # We'll convert to local dates after fetching
        c.execute('''SELECT created_at, total_amount
                     FROM orders 
                     WHERE status = 'completed' 
                     AND strftime('%Y-%m', created_at) = ?
                     ORDER BY created_at ASC''', 
                  (now.strftime('%Y-%m'),))
        
        orders = c.fetchall()
        conn.close()
        
        # Group orders by LOCAL date
        daily_breakdown = {}
        for order_row in orders:
            utc_time_str = order_row['created_at']
            total_amount = order_row['total_amount']
            
            # Convert UTC to local time
            utc_dt = datetime.strptime(utc_time_str, "%Y-%m-%d %H:%M:%S")
            utc_dt_aware = utc_dt.replace(tzinfo=timezone.utc)
            local_dt = utc_dt_aware.astimezone()
            local_date = local_dt.strftime('%Y-%m-%d')
            
            if local_date not in daily_breakdown:
                daily_breakdown[local_date] = {'date': local_date, 'revenue': 0, 'orders': 0}
            
            daily_breakdown[local_date]['revenue'] += total_amount
            daily_breakdown[local_date]['orders'] += 1
        
        # Convert to sorted list and calculate cumulative
        daily_data = sorted(daily_breakdown.values(), key=lambda x: x['date'])
        cumulative = 0
        for day in daily_data:
            cumulative += day['revenue']
            day['cumulative_revenue'] = cumulative
        
        total_revenue = sum(day['revenue'] for day in daily_data)
        total_orders = sum(day['orders'] for day in daily_data)
        
        return jsonify({
            "month": now.strftime('%B %Y'),
            "year_month": now.strftime('%Y-%m'),
            "total_orders": total_orders,
            "total_revenue": total_revenue,
            "daily_breakdown": daily_data
        }), 200
    
    except Exception as e:
        print(f"[API /api/reports/monthly] ERROR: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/csv/download/<date_str>', methods=['GET'])
def download_csv(date_str):
    """Download daily history CSV file"""
    try:
        csv_filename = f"daily_history_{date_str}.csv"
        csv_path = os.path.join(CSV_DIR, csv_filename)
        
        if not os.path.exists(csv_path):
            # Generate it if it doesn't exist
            export_daily_csv(date_str)
        
        return send_from_directory(CSV_DIR, csv_filename, as_attachment=True)
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/csv/list', methods=['GET'])
def list_csv_files():
    """List all available CSV files"""
    try:
        csv_files = []
        if os.path.exists(CSV_DIR):
            for file in sorted(os.listdir(CSV_DIR), reverse=True):
                if file.endswith('.csv'):
                    file_path = os.path.join(CSV_DIR, file)
                    file_size = os.path.getsize(file_path)
                    file_date = file.replace('daily_history_', '').replace('.csv', '')
                    csv_files.append({
                        'filename': file,
                        'date': file_date,
                        'size': file_size,
                        'download_url': f'/api/csv/download/{file_date}'
                    })
        
        return jsonify({"csv_files": csv_files}), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/receipts/store', methods=['POST'])
def store_receipt():
    """Store receipt automatically when order is completed"""
    try:
        data = request.json
        order_id = data.get('order_id')
        receipt_html = data.get('receipt_html')
        
        if not order_id or not receipt_html:
            return jsonify({"error": "Missing order_id or receipt_html"}), 400
        
        conn = get_db_connection()
        c = conn.cursor()
        
        c.execute('SELECT order_number FROM orders WHERE id = ?', (order_id,))
        result = c.fetchone()
        
        if not result:
            return jsonify({"error": "Order not found"}), 404
        
        order_number = result['order_number']
        receipt_token = str(uuid.uuid4())[:8].upper()
        receipt_filename = f"receipt_{order_id}_{receipt_token}.html"
        receipt_path = os.path.join(RECEIPTS_DIR, receipt_filename)
        
        # Save receipt HTML file
        with open(receipt_path, 'w', encoding='utf-8') as f:
            f.write(receipt_html)
        
        # Store in database
        c.execute('''INSERT INTO receipts 
                     (order_id, receipt_number, pdf_path, pdf_token)
                     VALUES (?, ?, ?, ?)''',
                  (order_id, f"RCP-{order_number}", receipt_path, receipt_token))
        
        conn.commit()
        conn.close()
        
        print(f"[Receipt Store] Stored receipt for order {order_number}")
        
        return jsonify({
            "message": "Receipt stored",
            "receipt_token": receipt_token,
            "receipt_filename": receipt_filename
        }), 201
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ============================================================================
# LEGACY ENDPOINTS (For backward compatibility with 2nd_draft)
# ============================================================================

@app.route('/place_order', methods=['POST'])
def legacy_place_order():
    """Legacy endpoint for cart placement"""
    try:
        order_data = request.json
        
        # Convert legacy format to new format
        items = [{'name': item, 'quantity': 1, 'price': 0} 
                for item in order_data.get('items', [])]
        
        new_order = {
            'order_type': 'parcel',
            'items': items,
            'table_number': order_data.get('table'),
            'notes': ''
        }
        
        # Use new endpoint
        response = place_order.__wrapped__()
        return response
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/get_orders', methods=['GET'])
def legacy_get_orders():
    """Legacy endpoint"""
    return get_orders()

@app.route('/update_order_status', methods=['POST'])
def legacy_update_status():
    """Legacy endpoint"""
    data = request.json
    return update_order_status(data.get('order_id'))

@app.route('/get_order_status', methods=['GET'])
def legacy_get_order_status():
    """Legacy endpoint for order status"""
    try:
        table_number = request.args.get('table')
        
        conn = get_db_connection()
        c = conn.cursor()
        
        c.execute('''SELECT status FROM orders 
                     WHERE table_number = ? 
                     ORDER BY created_at DESC LIMIT 1''', (table_number,))
        
        result = c.fetchone()
        conn.close()
        
        if result:
            return jsonify({"status": result['status']}), 200
        
        return jsonify({"status": "Not Found"}), 404
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/get_total_sales', methods=['GET'])
def legacy_get_total_sales():
    """Legacy endpoint for total sales"""
    try:
        conn = get_db_connection()
        c = conn.cursor()
        
        c.execute('''SELECT SUM(total_amount) as total 
                     FROM orders WHERE status = 'completed' ''')
        
        result = c.fetchone()
        conn.close()
        
        total = result['total'] if result['total'] else 0
        return jsonify({"total_sales": total}), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/cancel_order', methods=['POST'])
def legacy_cancel_order():
    """Legacy endpoint"""
    data = request.json
    return cancel_order(data.get('order_id'))

@app.route('/clear_past_orders', methods=['POST'])
def legacy_clear_orders():
    """Legacy endpoint"""
    try:
        conn = get_db_connection()
        c = conn.cursor()
        
        c.execute("DELETE FROM orders WHERE status = 'completed'")
        conn.commit()
        conn.close()
        
        return jsonify({"message": "Past orders cleared"}), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ============================================================================
# MAIN ENTRY POINT
# ============================================================================

if __name__ == '__main__':
    local_ip = get_local_ip()
    print("\n" + "="*60)
    print("🍽️  RestaurantOS - Restaurant Management System")
    print("="*60)
    print("\n📱 CUSTOMER PHONE ORDERING (Same WiFi Network):")
    print(f"   URL: http://{local_ip}:5000/customer")
    print(f"   Or:  http://{local_ip}:5000/phone")
    print(f"   Or:  http://{local_ip}:5000/menu")
    print("\n👨‍💼 STAFF HOST DASHBOARD:")
    print(f"   Local:  http://localhost:5000/host.html")
    print(f"   Network: http://{local_ip}:5000/host.html")
    print("\n🏪 WELCOME PAGE:")
    print(f"   http://localhost:5000")
    print(f"   http://{local_ip}:5000")
    print("\n📊 API ENDPOINTS:")
    print(f"   http://localhost:5000/api/")
    print(f"   Network Info: http://{local_ip}:5000/network-access")
    print("\n" + "="*60)
    print("Starting Flask Server...")
    print("="*60 + "\n")
    app.run(debug=True, host='0.0.0.0', port=5000)
