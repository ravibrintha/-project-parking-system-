# 🚗 ParkSmart — Project Structure & Setup Guide

---

## 📁 Complete Project File Structure

```
parkingsystem/
│
├── 📄 README.md
│
├── 🐍 backend/
│   ├── app.py                        ← Flask app factory (entry point)
│   ├── requirements.txt              ← Python dependencies
│   ├── .env.example                  ← Environment variable template
│   │
│   ├── routes/                       ← API Blueprint routes
│   │   ├── __init__.py
│   │   ├── auth_routes.py            ← POST /register, POST /login, GET/PUT /profile
│   │   ├── parking_routes.py         ← GET /locations, GET /slots, GET /availability
│   │   ├── booking_routes.py         ← POST /book, POST /cancel, GET /history
│   │   ├── admin_routes.py           ← Admin CRUD: locations, users, bookings
│   │   ├── ml_routes.py              ← POST /predict, POST /best-time, GET /forecast
│   │   └── frontend_routes.py        ← Serves HTML pages (/, /dashboard, /admin)
│   │
│   ├── models/
│   │   ├── __init__.py
│   │   └── schemas.py                ← MongoDB collection schemas (documentation)
│   │
│   ├── services/
│   │   ├── __init__.py
│   │   └── booking_service.py        ← Booking logic, QR generation, auto-release
│   │
│   └── ml/
│       ├── __init__.py
│       ├── train_model.py            ← ML training script (run separately)
│       └── parking_model.pkl         ← Trained model file (generated after training)
│
├── 🌐 frontend/
│   ├── templates/                    ← Flask Jinja2 templates
│   │   ├── index.html                ← Landing page (Login + Register)
│   │   ├── dashboard.html            ← User dashboard (book, history, ML)
│   │   └── admin.html                ← Admin panel (manage lots, slots, users)
│   │
│   └── static/
│       ├── css/                      ← (optional custom CSS files)
│       ├── js/                       ← (optional custom JS files)
│       └── img/                      ← (optional images)
│
└── 📜 scripts/
    └── seed_db.py                    ← Seeds MongoDB with demo data

```

---

## 🗄️ MongoDB Collections

| Collection         | Purpose                                          |
|--------------------|--------------------------------------------------|
| `users`            | User accounts (name, email, hashed password, role) |
| `parking_locations`| Parking facility details, coordinates, amenities |
| `parking_slots`    | Individual slots (number, floor, type, status)   |
| `bookings`         | Booking records with QR code, status, arrival time |
| `historical_data`  | Occupancy records used for ML model training     |

---

## ✅ Step-by-Step: How to Run the Project

### STEP 1 — Install Prerequisites

Make sure the following are installed on your system:

```
✅ Python 3.10 or higher     → python --version
✅ MongoDB (local or Atlas)  → mongod --version
✅ pip (package manager)     → pip --version
```

Download MongoDB Community: https://www.mongodb.com/try/download/community

---

### STEP 2 — Download / Clone the Project

If you downloaded the zip file, extract it:
```
Unzip parkingsystem.zip
Open the extracted parkingsystem/ folder
```

Or if using git:
```bash
git clone <your-repo-url>
cd parkingsystem
```

---

### STEP 3 — Start MongoDB

**Local MongoDB:**
```bash
# On Linux/macOS
mongod

# On Windows (Run as Administrator)
net start MongoDB

# OR start manually
"C:\Program Files\MongoDB\Server\7.0\bin\mongod.exe"
```

**MongoDB Atlas (Cloud):**
- Sign up at https://cloud.mongodb.com
- Create a free cluster
- Get your connection string (looks like: `mongodb+srv://user:pass@cluster.mongodb.net/parkingsystem`)

---

### STEP 4 — Set Up Python Environment

```bash
# Navigate to backend folder
cd parkingsystem/backend

# (Recommended) Create a virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate

# On macOS/Linux:
source venv/bin/activate

# Install all dependencies
pip install -r requirements.txt
```

---

### STEP 5 — Configure Environment Variables

```bash
# In the backend/ folder, copy the example env file
cp .env.example .env
```

Now open `.env` and edit the values:
```
# .env file
FLASK_ENV=development
SECRET_KEY=any-random-string-here
JWT_SECRET_KEY=another-random-string-here

# For local MongoDB:
MONGO_URI=mongodb://localhost:27017/parkingsystem

# For MongoDB Atlas (replace with your actual URI):
# MONGO_URI=mongodb+srv://username:password@cluster0.mongodb.net/parkingsystem
```

---

### STEP 6 — Seed the Database with Demo Data

```bash
# Navigate to scripts folder (from project root)
cd parkingsystem/scripts

# Run the seed script
python seed_db.py
```

**What this creates:**
- ✅ Admin account   → `admin@parking.com` / `admin123`
- ✅ Demo user       → `john@example.com` / `user123`
- ✅ 3 parking locations
- ✅ ~180 parking slots (Regular, Handicap, EV types)

---

### STEP 7 — (Optional) Train the ML Model

```bash
cd parkingsystem/backend/ml

# Train the model (uses synthetic data if DB has < 100 records)
python train_model.py

# Output: parking_model.pkl  ← saved in the ml/ folder
```

> **Note:** The system works WITHOUT training. It falls back to a heuristic occupancy model automatically. Training improves prediction accuracy.

---

### STEP 8 — Start the Flask Server

```bash
# Make sure you are in the backend/ folder with venv activated
cd parkingsystem/backend

python app.py
```

You should see:
```
 * Running on http://0.0.0.0:5000
 * Debug mode: on
```

---

### STEP 9 — Open in Browser

| URL | Page |
|-----|------|
| `http://localhost:5000` | Landing / Login page |
| `http://localhost:5000/dashboard` | User Dashboard |
| `http://localhost:5000/admin` | Admin Panel |

---

## 🔑 Login Credentials (after seeding)

| Role  | Email                | Password |
|-------|----------------------|----------|
| Admin | admin@parking.com    | admin123 |
| User  | john@example.com     | user123  |

---

## 🏢 How to Add a New Parking Lot (Admin)

1. Open `http://localhost:5000/admin`
2. Log in with admin credentials
3. Click the **"+ Add Parking Lot"** button (top-right)
4. A slide-in drawer will open with 4 steps:

| Step | What to fill |
|------|-------------|
| 1 – Location Info | Name, address, type, hours, coordinates, pricing |
| 2 – Slot Config   | Number of floors, slots per floor, breakdown by type (Regular/Handicap/EV) with live preview |
| 3 – Amenities     | Check which amenities are available (CCTV, EV Charging, etc.) |
| 4 – Review        | Confirm all details before submission |

5. Click **"🏢 Create Parking Lot"** — slots are auto-generated and the lot goes live immediately.

---

## 🔌 Key API Endpoints

```
POST   /api/auth/register          Register new user
POST   /api/auth/login             Login and get JWT token
GET    /api/parking/locations      List all active locations
GET    /api/parking/locations/:id/slots   Get slots for a location
POST   /api/bookings/             Create a new booking (JWT required)
POST   /api/bookings/:id/cancel   Cancel a booking (JWT required)
GET    /api/bookings/history      User booking history (JWT required)
POST   /api/ml/predict            Predict occupancy at a given time
POST   /api/ml/best-time          Suggest best arrival time
GET    /api/ml/forecast/:id       Hourly occupancy forecast
POST   /api/admin/locations       Add new parking location (Admin JWT)
GET    /api/admin/dashboard       System stats (Admin JWT)
GET    /api/admin/bookings        All bookings with filters (Admin JWT)
GET    /api/admin/users           All users (Admin JWT)
```

---

## 🛑 Troubleshooting

| Problem | Solution |
|---------|----------|
| `pymongo.errors.ServerSelectionTimeoutError` | MongoDB not running. Start `mongod` |
| `ModuleNotFoundError` | Run `pip install -r requirements.txt` in venv |
| Port 5000 already in use | Change port: `python app.py --port 5001` or kill the process |
| JWT errors on protected routes | Token expired — log in again |
| Bookings not auto-releasing | APScheduler needs the app running; check console for `[auto-release]` logs |
| ML returns "heuristic" confidence | Run `python ml/train_model.py` to generate `parking_model.pkl` |

---

## 🚀 Production Deployment

```bash
# Using Gunicorn (Linux/macOS)
pip install gunicorn
gunicorn "app:create_app()" -w 4 -b 0.0.0.0:5000 --timeout 120

# Set environment variables for production:
FLASK_ENV=production
SECRET_KEY=<very-long-random-string>
JWT_SECRET_KEY=<another-very-long-random-string>
MONGO_URI=<your-atlas-connection-string>
```

---

*ParkSmart — Built with Flask · MongoDB · Scikit-learn*
