# 📡 API Documentation

## Base URL

```
http://localhost:5000
```

For network access, replace `localhost` with your IP address (e.g., `192.168.0.100:5000`)

---

## 🍽️ Order Endpoints

### Get Active Orders
```http
GET /api/orders
```
**Description**: Retrieve all active orders (placed, in_progress, ready)

**Response**:
```json
[
  {
    "id": 1,
    "order_number": "ORD-001",
    "order_type": "dine_in",
    "table_number": 5,
    "items": [
      {"name": "Biryani", "price": 250, "quantity": 1}
    ],
    "total_amount": 262.5,
    "status": "placed",
    "created_at": "2026-04-22 10:30:45"
  }
]
```

---

### Create Order
```http
POST /api/orders
Content-Type: application/json
```

**Request Body**:
```json
{
  "order_type": "phone",
  "customer_name": "Ahmed",
  "phone_number": "01712345678",
  "payment_method": "cash",
  "items": [
    {"name": "Biryani", "price": 250, "quantity": 2}
  ],
  "subtotal": 500,
  "tax_amount": 25,
  "total_amount": 525,
  "notes": "Extra spicy"
}
```

**Response** (201):
```json
{
  "message": "Order placed successfully",
  "order_id": 1,
  "order_number": "ORD-001",
  "order_type": "phone",
  "total_amount": 525
}
```

---

### Get Specific Order
```http
GET /api/orders/<order_id>
```

**Response**:
```json
{
  "id": 1,
  "order_number": "ORD-001",
  "order_type": "phone",
  "customer_name": "Ahmed",
  "phone_number": "01712345678",
  "items": [...],
  "total_amount": 525,
  "status": "placed"
}
```

---

### Update Order Status
```http
PATCH /api/orders/<order_id>/status
Content-Type: application/json
```

**Request Body**:
```json
{
  "status": "completed"
}
```

**Status Values**: `placed`, `in_progress`, `ready`, `completed`, `cancelled`

**Response** (200):
```json
{
  "message": "Order updated to completed"
}
```

---

### Get Order History (Today Only)
```http
GET /api/orders/history/all
```

**Description**: Get completed and cancelled orders from today only

**Response**:
```json
[
  {
    "id": 1,
    "order_number": "ORD-001",
    "order_type": "phone",
    "items": [...],
    "payment_method": "cash",
    "total_amount": 525,
    "status": "completed",
    "created_at": "2026-04-22 10:30:45"
  }
]
```

---

### Apply Discount
```http
PATCH /api/orders/<order_id>/discount
Content-Type: application/json
```

**Request Body**:
```json
{
  "discount_percentage": 10,
  "discount_reason": "VIP customer"
}
```

**Response**:
```json
{
  "message": "Discount applied",
  "new_total": 472.5
}
```

---

## 💳 Payment Endpoints

### Record Payment
```http
POST /api/payments
Content-Type: application/json
```

**Request Body**:
```json
{
  "order_id": 1,
  "payment_method": "card",
  "amount": 525,
  "transaction_id": "TXN-12345"
}
```

**Response** (200):
```json
{
  "message": "Payment recorded"
}
```

---

## 📊 Report Endpoints

### Get Daily Report
```http
GET /api/reports/daily
```

**Description**: Get today's sales report with all metrics

**Response**:
```json
{
  "date": "2026-04-22",
  "total_orders": 15,
  "total_revenue": 8500,
  "dine_in_orders": 8,
  "dine_in_revenue": 4200,
  "parcel_orders": 4,
  "parcel_revenue": 2800,
  "phone_orders": 3,
  "phone_revenue": 1500,
  "cash_revenue": 5000,
  "card_revenue": 2500,
  "bkash_revenue": 800,
  "nagad_revenue": 200,
  "tax_collected": 425,
  "discount_total": 150,
  "orders": [...]
}
```

---

### Get Monthly Report
```http
GET /api/reports/monthly
```

**Description**: Get monthly revenue breakdown with daily details

**Response**:
```json
{
  "month": "April 2026",
  "year_month": "2026-04",
  "total_orders": 450,
  "total_revenue": 125000,
  "daily_breakdown": [
    {
      "date": "2026-04-01",
      "orders": 15,
      "revenue": 4500,
      "cumulative_revenue": 4500
    },
    {
      "date": "2026-04-02",
      "orders": 12,
      "revenue": 3800,
      "cumulative_revenue": 8300
    }
  ]
}
```

---

### Get Weekly Report
```http
GET /api/reports/weekly
```

**Description**: Get last 7 days sales report

**Response**:
```json
{
  "period": "2026-04-16 to 2026-04-22",
  "total_orders": 95,
  "total_revenue": 28500,
  "daily_breakdown": [...]
}
```

---

### Get Item Performance
```http
GET /api/reports/items-performance
```

**Description**: Get best-selling items analysis

**Response**:
```json
{
  "total_items": 12,
  "items": [
    {
      "name": "Biryani",
      "units_sold": 145,
      "revenue": 36250,
      "orders": 95
    }
  ]
}
```

---

## 📥 CSV Export Endpoints

### List Available CSV Files
```http
GET /api/csv/list
```

**Response**:
```json
{
  "csv_files": [
    {
      "filename": "daily_history_2026-04-22.csv",
      "date": "2026-04-22",
      "size": 2048,
      "download_url": "/api/csv/download/2026-04-22"
    }
  ]
}
```

---

### Download CSV
```http
GET /api/csv/download/<date>
```

**Parameters**:
- `date`: Format `YYYY-MM-DD`

**Response**: CSV file download

**CSV Columns**:
```
Order ID, Order #, Type, Items, Payment Method, Amount (৳), Status, Time
```

---

## 📋 Menu Endpoints

### Get Menu
```http
GET /api/menu
```

**Response**:
```json
{
  "section1": {
    "categories": [...]
  },
  "section2": {
    "categories": [...]
  }
}
```

---

### Add Menu Item
```http
POST /api/menu/items
Content-Type: application/json
```

**Request Body**:
```json
{
  "name": "Chicken Tikka",
  "description": "Marinated chicken",
  "section": "section1",
  "category": "Mains",
  "price": 350,
  "is_veg": false,
  "is_spicy": true,
  "is_popular": true,
  "is_new": false
}
```

---

## 💾 Receipt Endpoints

### Store Receipt
```http
POST /api/receipts/store
Content-Type: application/json
```

**Request Body**:
```json
{
  "order_id": 1,
  "receipt_html": "<html>...</html>"
}
```

**Response** (201):
```json
{
  "message": "Receipt stored",
  "receipt_token": "ABC12345",
  "receipt_filename": "receipt_1_ABC12345.html"
}
```

---

## 🌐 Network Endpoints

### Get Network Access Info
```http
GET /network-access
```

**Response**:
```json
{
  "local_ip": "192.168.0.100",
  "customer_url": "http://192.168.0.100:5000/customer",
  "phone_url": "http://192.168.0.100:5000/phone",
  "menu_url": "http://192.168.0.100:5000/menu"
}
```

---

## Error Responses

### 400 - Bad Request
```json
{
  "error": "Invalid request parameters"
}
```

### 404 - Not Found
```json
{
  "error": "Order not found"
}
```

### 500 - Server Error
```json
{
  "error": "Internal server error"
}
```

---

## Status Codes

| Code | Meaning |
|------|---------|
| 200 | Success |
| 201 | Created |
| 400 | Bad Request |
| 404 | Not Found |
| 500 | Server Error |

---

## Rate Limiting

No rate limiting implemented. For production, consider adding rate limiting.

---

## Authentication

Currently no authentication. Implement JWT or API keys for production use.

---

## Example Usage

### Create and Complete an Order
```bash
# 1. Create order
curl -X POST http://localhost:5000/api/orders \
  -H "Content-Type: application/json" \
  -d '{
    "order_type": "phone",
    "customer_name": "Ahmed",
    "phone_number": "01712345678",
    "payment_method": "cash",
    "items": [{"name": "Biryani", "price": 250, "quantity": 1}],
    "total_amount": 262.5
  }'

# 2. Update status to completed
curl -X PATCH http://localhost:5000/api/orders/1/status \
  -H "Content-Type: application/json" \
  -d '{"status": "completed"}'

# 3. Get today's report
curl http://localhost:5000/api/reports/daily

# 4. Download CSV
curl http://localhost:5000/api/csv/download/2026-04-22 -o history.csv
```

---

See [README.md](README.md) for installation and [FEATURES.md](FEATURES.md) for feature details.
