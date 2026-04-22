# 🍽️ RestaurantOS

A modern, full-featured restaurant management and ordering system built for Bangladesh. Designed for single-operator restaurants to manage dine-in, takeaway, and phone/WiFi orders efficiently.

**Live Access:**
- 🖥️ **Staff Dashboard**: `http://localhost:5000/staff-portal`
- 📱 **Customer Menu**: `http://localhost:5000/customer`
- 🛜 **WiFi Ordering**: `http://localhost:5000/wifi`

---

## ✨ Features

### 📋 Order Management
- **Multiple Order Types**: Dine-in, Takeaway, Phone orders
- **Real-time Order Tracking**: Active orders with status updates (Placed → In Progress → Ready → Completed)
- **Quick Actions**: Status updates, discounts, cancellations
- **Order History**: Complete history with payment methods and item details
- **Daily Revenue Reset**: Automatically resets each day

### 💳 Payment Processing
- Multiple payment methods: **Cash, Card, bKash, Nagad**
- Payment method required for phone orders
- Payment tracking per order

### 📊 Reporting & Analytics
- **Daily Sales Report**: Total orders, revenue, breakdown by order type
- **Monthly Revenue Tracker**: Interactive line chart showing daily and cumulative revenue
- **Payment Breakdown**: Revenue by payment method
- **Tax & Discount Tracking**: Automatic calculations

### 📥 Data Export
- **Daily CSV Export**: Order history with all details
- **Automatic CSV Generation**: Updates when orders are completed
- **Date-based Downloads**: Select any date to download history

### 💰 Currency & Localization
- **Bangladeshi Taka (৳)** throughout the application
- **Local Timezone Support**: Automatic UTC to local time conversion
- **Bengali Language**: UI elements in Bengali

### 🔧 Additional Features
- QR code generation for WiFi ordering
- Receipt storage and management
- Automatic receipt backup
- Menu management
- Order audit logging

---

## 🛠️ Technology Stack

| Layer | Technology |
|-------|-----------|
| **Frontend** | HTML5, CSS (Tailwind), Vanilla JavaScript |
| **Backend** | Python, Flask |
| **Database** | SQLite |
| **Charts** | Chart.js |
| **Currency** | Bangladeshi Taka (৳) |

---

## 📦 Installation

### Requirements
- Python 3.8+
- pip (Python package manager)

### Quick Start

1. **Clone the repository**
   ```bash
   git clone https://github.com/Ab-Fardin/restaurantOS.git
   cd restaurantOS
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**
   ```bash
   python server.py
   ```

4. **Access the application**
   - Staff Dashboard: [http://localhost:5000/staff-portal](http://localhost:5000/staff-portal)
   - Customer Menu: [http://localhost:5000/customer](http://localhost:5000/customer)
   - WiFi Ordering: [http://localhost:5000/wifi](http://localhost:5000/wifi)

---

## 📁 Project Structure

```
restaurantOS/
├── server.py                 # Main Flask application & all API endpoints
├── restaurant.db            # SQLite database
├── requirements.txt         # Python dependencies
│
├── View/                    # HTML interface
│   ├── index.html          # Customer ordering menu
│   ├── host.html           # Staff dashboard
│   ├── cart.html           # Shopping cart
│   ├── order_success.html  # Order confirmation
│   └── wifi-order.html     # WiFi ordering page
│
├── data/                    # Application data
│   ├── csv/                # Daily history exports
│   ├── csv_exports/        # Additional exports
│   └── receipts/           # Receipt files
│
└── public/                  # Static assets
```

---

## 🚀 API Endpoints

### Orders
- `GET /api/orders` - Get active orders
- `POST /api/orders` - Create new order
- `GET /api/orders/<id>` - Get specific order
- `PATCH /api/orders/<id>/status` - Update order status
- `GET /api/orders/history/all` - Get completed orders (today only)

### Reports
- `GET /api/reports/daily` - Daily sales report
- `GET /api/reports/monthly` - Monthly revenue breakdown
- `GET /api/reports/weekly` - Weekly sales summary

### Data Export
- `GET /api/csv/list` - List available CSV files
- `GET /api/csv/download/<date>` - Download CSV for specific date

### Menu
- `GET /api/menu` - Get menu items
- `POST /api/menu/items` - Add menu item

### Payments
- `POST /api/payments` - Record payment

---

## 💡 Key Functionality

### Creating a Phone Order
1. Go to "New Order" tab in Staff Dashboard
2. Enter customer name and phone number
3. **Select payment method** (Cash, Card, bKash, Nagad)
4. Add items from the menu
5. Click "Create Order"
6. Payment method is automatically recorded

### Exporting Daily History
1. Go to "Reports" tab
2. Click "🗓️ Export Today" for today's history
3. Or select a date and click "📊 Download CSV"
4. CSV includes: Order ID, Type, Items, Payment Method, Amount, Status, Time

### Viewing Monthly Revenue
1. Go to "Reports" tab
2. View "📅 Monthly Revenue Tracker"
3. Interactive chart shows daily and cumulative revenue
4. Stats cards display month total revenue and orders

---

## 🔐 Features Implemented

- ✅ Daily revenue auto-reset
- ✅ Payment method capture for phone orders
- ✅ Automatic CSV export on order completion
- ✅ Monthly revenue tracking with graph
- ✅ Receipt auto-storage
- ✅ Payment method column in order history
- ✅ Bangladeshi Taka currency (৳)
- ✅ Local timezone support
- ✅ QR code generation for WiFi orders

---

## 🐛 Troubleshooting

### Database Issues
```bash
# Reset database
rm restaurant.db
python server.py
```

### Port Already in Use
```bash
# Change PORT in .env or run on different port
python -m uvicorn app.main:app --port 8001
```
