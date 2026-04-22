# 📦 Installation Guide

## System Requirements

- **Python**: 3.8 or higher
- **Operating System**: Windows, macOS, or Linux
- **Disk Space**: ~100MB (including dependencies)
- **RAM**: 512MB minimum (1GB recommended)

---

## Installation Steps

### 1. Prerequisites Check

Verify Python is installed:
```bash
python --version
# or
python3 --version
```

Should show Python 3.8 or higher.

### 2. Clone the Repository

```bash
git clone https://github.com/Ab-Fardin/restaurantOS.git
cd restaurantOS
```

### 3. Create Virtual Environment (Recommended)

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Run the Application

```bash
python server.py
```

You should see output like:
```
============================================================
🍽️  RestaurantOS - Restaurant Management System
============================================================

📱 CUSTOMER PHONE ORDERING (Same WiFi Network):
   URL: http://192.168.0.100:5000/customer
   
👨‍💼 STAFF HOST DASHBOARD:
   Local:  http://localhost:5000/staff-portal
   Network: http://192.168.0.100:5000/staff-portal

============================================================
Running on http://127.0.0.1:5000
```

### 6. Access the Application

- **Staff Dashboard**: [http://localhost:5000/staff-portal](http://localhost:5000/staff-portal)
- **Customer Menu**: [http://localhost:5000/customer](http://localhost:5000/customer)
- **Network Access**: Replace `localhost` with your IP address (e.g., `192.168.0.100`)

---

## Database Initialization

The SQLite database is automatically created on first run with all required tables:
- `orders`
- `payments`
- `receipts`
- `menu_items`
- `audit_logs`

---

## Troubleshooting

### "ModuleNotFoundError: No module named 'flask'"
**Solution**: Ensure dependencies are installed
```bash
pip install -r requirements.txt
```

### Port Already in Use (Address already in use)
**Solution**: Either stop the other process or run on a different port:
```bash
# Edit server.py and change the port, or:
python server.py  # Default is 5000
```

### Can't access from other computers
**Solution**: 
1. Find your local IP: `ipconfig` (Windows) or `ifconfig` (macOS/Linux)
2. Use that IP instead of `localhost`
3. Ensure firewall allows port 5000

### Database Error
**Solution**: Delete `restaurant.db` to start fresh
```bash
del restaurant.db  # Windows
rm restaurant.db   # macOS/Linux
```
Then restart the application.

---

## Configuration

### Network Access
The application automatically detects your local IP and provides access URLs:
- Local: `http://localhost:5000`
- Network: `http://<your-ip>:5000`

### Data Storage
- **Database**: `restaurant.db` (SQLite)
- **CSV Exports**: `data/csv/`
- **Receipts**: `data/receipts/`

---

## Next Steps

1. **Access the Staff Dashboard**: [http://localhost:5000/staff-portal](http://localhost:5000/staff-portal)
2. **Explore Features**: Create orders, check reports, download CSVs
3. **Configure Menu**: Add your restaurant's menu items (if needed)

---

## Need Help?

- Check the README.md for feature overview
- See API.md for API documentation
- Open an issue on GitHub for support

