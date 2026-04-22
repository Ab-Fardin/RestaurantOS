# ✨ Features Overview

## 📋 Order Management System

### Order Types
- **Dine-In**: Customers eating at restaurant
- **Takeaway**: Customers taking food away
- **Phone**: Orders placed via phone with payment method

### Order Workflow
```
Created (Placed) → In Progress (Kitchen) → Ready → Completed/Cancelled
```

### Quick Actions
- ⏱️ **Update Status**: Move orders through workflow
- 💰 **Apply Discount**: Percentage-based discounts
- ❌ **Cancel Orders**: Cancel with reason
- 👀 **View Details**: See full order information
- 📞 **Customer Contact**: Phone/table information

---

## 💳 Payment Processing

### Supported Payment Methods
1. **💵 Cash** - Direct payment
2. **💳 Card** - Card transactions
3. **📱 bKash** - Mobile money (Bangladesh)
4. **📱 Nagad** - Mobile money (Bangladesh)

### Payment Features
- Payment method **required for phone orders**
- Automatic payment recording
- Payment breakdown in reports
- Revenue tracking by payment method

---

## 📊 Reports & Analytics

### Daily Sales Report
- Total orders count
- Total revenue (৳)
- Breakdown by order type:
  - Dine-in orders & revenue
  - Takeaway orders & revenue
  - Phone orders & revenue
- Payment method breakdown:
  - Cash revenue
  - Card revenue
  - bKash revenue
  - Nagad revenue
- Average order value
- Tax collected
- Total discounts applied

### Monthly Revenue Tracker
- **Interactive Line Chart** showing:
  - Daily revenue (daily totals)
  - Cumulative revenue (running total)
- Date-based filtering
- Month overview cards
- Quick statistics

---

## 📥 Data Export

### Daily CSV Export
**File Format**: `daily_history_YYYY-MM-DD.csv`

**Columns**:
| Column | Description |
|--------|-------------|
| Order ID | Unique order identifier |
| Order # | Display order number |
| Type | DINE_IN, TAKEAWAY, or PHONE |
| Items | Item names with quantities |
| Payment Method | Cash, Card, bKash, Nagad, or N/A |
| Amount (৳) | Total order amount in Bangladeshi Taka |
| Status | COMPLETED or CANCELLED |
| Time | Order completion time (local timezone) |

### Export Options
- **Export Today**: Download current day's history
- **Select Date**: Pick any past date
- **CSV List**: View all available export files
- **Auto-triggered**: CSV updates when orders complete

---

## 💰 Financial Features

### Automatic Calculations
- **Subtotal**: Sum of all items
- **Tax**: 5% of subtotal (configurable)
- **Discounts**: Percentage-based, applied at order level
- **Service Charge**: Optional per-order charge
- **Total**: Subtotal - Discount + Tax + Service Charge

### Daily Revenue
- **Auto-reset**: Resets to ৳0 at midnight
- **Real-time**: Updates as orders complete
- **Breakdown**: Shows by order type and payment method

---

## 🌍 Localization

### Currency
- **Bangladeshi Taka (৳)**: Used throughout the application
- **Symbol**: ৳ (U+09F3)
- **Formatting**: ৳2,500 (example)

### Timezone
- **Storage**: UTC in database
- **Display**: Automatic conversion to local time
- **Format**: Human-readable with date and time

### Language
- Bengali text in UI elements
- Bengali number formatting where applicable

---

## 📱 WiFi Ordering System

### QR Code Generation
- Automatic QR code display on dashboard
- Printable QR code format
- Scans to customer ordering page
- Mobile-responsive interface

### Customer Ordering
- Browse full menu
- Add items to cart
- View running total
- Place order with phone number
- Confirmation page with order number

---

## 🔐 Security & Data

### Audit Logging
- All order changes logged
- Status change tracking
- Payment recording audit trail
- Discount application logging

### Data Storage
- **Database**: SQLite (portable)
- **Backups**: CSV exports serve as backup
- **Receipts**: Auto-stored HTML files
- **No cloud required**: Fully local operation

---

## 🎨 User Interface

### Staff Dashboard
- **Real-time Updates**: 1-second refresh
- **Color-coded Status**: Visual order status
- **Responsive Design**: Works on desktop and tablet
- **Tab-based Navigation**: 
  - Active Orders
  - History
  - Reports
  - New Order
  - WiFi Orders

### Customer Menu
- **Category-based**: Organized by food type
- **Item Details**: Price, veg/non-veg, spicy indicator
- **Simple Ordering**: Add to cart → Checkout
- **Mobile Friendly**: Works on smartphones

---

## 📈 Analytics & Insights

### Order Metrics
- Average order value
- Orders per day
- Revenue trends
- Payment method popularity
- Peak order times
- Popular items tracking

### Performance Indicators
- Order completion rate
- Cancellation rate
- Discount usage
- Revenue per order type
- Cash vs Card ratio

---

## 🚀 Performance Features

- **Fast Load Time**: Vanilla JavaScript, no build process
- **Real-time Updates**: WebSocket-ready architecture
- **Efficient Storage**: SQLite for portability
- **Responsive Design**: Works on all screen sizes
- **Offline Capable**: Local database, no cloud dependency

---

## 🔧 Technical Features

- RESTful API design
- JSON data format
- Error handling and logging
- CORS enabled for network access
- Flask-based architecture
- Automatic database initialization

---

## 🎯 Future Enhancement Possibilities

- Multi-location support
- Inventory management
- Staff time tracking
- Kitchen display system (KDS)
- Customer feedback collection
- Loyalty program integration
- Advanced analytics dashboard
- Print receipt functionality

---

See [README.md](README.md) for installation and [API.md](API.md) for technical details.
