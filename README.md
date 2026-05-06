# 🚗 ParkSmart — Real-Time Parking Availability & Booking System

A full-stack web application with ML-powered parking predictions, real-time slot tracking, QR-code entry, and a complete admin dashboard.

---

## 🏗️ Tech Stack

| Layer       | Technology                                  |
|-------------|---------------------------------------------|
| Frontend    | HTML5, CSS3, Vanilla JS (AJAX, real-time)   |
| Backend     | Python 3.11+ / Flask 3.0                    |
| Database    | MongoDB (via flask-pymongo)                 |
| Auth        | JWT (flask-jwt-extended) + bcrypt           |
| ML          | Scikit-learn (Random Forest / Gradient Boosting) |
| Scheduler   | APScheduler (auto-release expired bookings) |
| QR Codes    | qrcode + Pillow                             |

---

## 📁 Project Structure

```
parkingsystem/
├── backend/
│   ├── app.py                  ← Flask app factory & entry point
│   ├── requirements.txt
│   ├── .env.example            ← Copy to .env and fill in values
│   ├── routes/
│   │   ├── auth_routes.py      ← Register, login, profile
│   │   ├── parking_routes.py   ← Locations, slots, availability
│   │   ├── booking_routes.py   ← Book, cancel, history, QR
│   │   ├── admin_routes.py     ← Admin dashboard CRUD
│   │   ├── ml_routes.py        ← Predictions & forecast
│   │   └── frontend_routes.py  ← Serve HTML pages
│   ├── models/
│   │   └── schemas.py          ← MongoDB collection schemas
│   ├── services/
│   │   └── booking_service.py  ← Business logic, QR generation
│   └── ml/
│       └── train_model.py      ← ML training script
├── frontend/
│   ├── templates/
│   │   ├── index.html          ← Landing / Login / Register page
│   │   ├── dashboard.html      ← User dashboard
│   │   └── admin.html          ← Admin panel
│   └── static/
│       ├── css/                ← (optional additional styles)
│       └── js/                 ← (optional additional scripts)
└── scripts/
    └── seed_db.py              ← Seed MongoDB with demo data
```

---

## ⚡ Quick Start

### 1. Prerequisites
- Python 3.11+
- MongoDB running locally (or MongoDB Atlas URI)

### 2. Install dependencies
```bash
cd backend
pip install -r requirements.txt
```

### 3. Configure environment
```bash
cp .env.example .env
# Edit .env: set MONGO_URI, JWT_SECRET_KEY, etc.
```

### 4. Seed the database
```bash
cd ../scripts
python seed_db.py
# Creates demo admin, users, 3 locations and ~180 slots
```

### 5. (Optional) Train the ML model
```bash
cd ../backend/ml
python train_model.py
# Outputs: parking_model.pkl  (used by /api/ml/* endpoints)
# Falls back to heuristic if no model file is present
```

### 6. Run the server
```bash
cd ../backend
python app.py
# Server starts at http://localhost:5000
```

### 7. Open in browser
| URL | Description |
|---|---|
| http://localhost:5000 | Landing page (Login / Register) |
| http://localhost:5000/dashboard | User dashboard |
| http://localhost:5000/admin | Admin panel |

**Demo credentials** (after seeding):
| Role  | Email                | Password |
|-------|----------------------|----------|
| Admin | admin@parking.com    | admin123 |
| User  | john@example.com     | user123  |

---

## 🔌 REST API Reference

### Auth  (`/api/auth`)
| Method | Endpoint    | Description          | Auth |
|--------|-------------|----------------------|------|
| POST   | /register   | Create account       | –    |
| POST   | /login      | Get JWT token        | –    |
| GET    | /profile    | Fetch own profile    | JWT  |
| PUT    | /profile    | Update profile       | JWT  |

### Parking (`/api/parking`)
| Method | Endpoint                            | Description          | Auth |
|--------|-------------------------------------|----------------------|------|
| GET    | /locations                          | All active locations | –    |
| GET    | /locations/:id                      | Single location      | –    |
| GET    | /locations/:id/slots                | Slots for location   | JWT  |
| GET    | /locations/:id/availability         | Live slot summary    | –    |

### Bookings (`/api/bookings`)
| Method | Endpoint              | Description           | Auth |
|--------|-----------------------|-----------------------|------|
| POST   | /                     | Create booking        | JWT  |
| GET    | /history              | Booking history       | JWT  |
| GET    | /:id                  | Single booking + QR   | JWT  |
| POST   | /:id/cancel           | Cancel booking        | JWT  |
| POST   | /:id/checkin          | Mark arrived          | JWT  |
| POST   | /:id/checkout         | Release slot          | JWT  |

### ML (`/api/ml`)
| Method | Endpoint            | Description                     | Auth |
|--------|---------------------|---------------------------------|------|
| POST   | /predict            | Predict occupancy at given time | –    |
| POST   | /best-time          | Suggest best arrival time       | –    |
| GET    | /forecast/:id       | Hourly forecast for today       | –    |

### Admin (`/api/admin`) — Admin JWT required
| Method | Endpoint                  | Description             |
|--------|---------------------------|-------------------------|
| GET    | /dashboard                | System stats            |
| POST   | /locations                | Add location + slots    |
| PUT    | /locations/:id            | Update location         |
| DELETE | /locations/:id            | Deactivate location     |
| PUT    | /slots/:id                | Update slot status      |
| GET    | /users                    | List all users          |
| POST   | /users/:id/toggle         | Activate/deactivate     |
| GET    | /bookings                 | All bookings (filtered) |

---

## 🤖 Machine Learning

The ML module (`backend/ml/train_model.py`) trains on `historical_data` in MongoDB.

**Features used:**
- Hour of day, day of week, month
- Is weekend, morning rush, evening rush, lunch hour
- Is holiday, is special event

**Models compared:**
- `RandomForestRegressor` (n_estimators=100)
- `GradientBoostingRegressor` (n_estimators=100)

The better model (lower MAE) is saved as `parking_model.pkl` and loaded by Flask at runtime.

When no trained model is available, the system falls back to a **heuristic occupancy model** based on time-of-day patterns.

**Prediction API example:**
```bash
curl -X POST http://localhost:5000/api/ml/predict \
  -H "Content-Type: application/json" \
  -d '{"location_id":"<id>","target_time":"2024-12-01T18:00:00"}'
```

---

## ⏱ Auto-Release System

APScheduler runs every **5 minutes** to find bookings where:
- Status is `pending` or `active`
- `expiry_time` has passed (arrival_time + 15 min grace)

These bookings are marked `expired` and their slots are returned to `available`.

---

## 📦 Production Deployment

```bash
# Using Gunicorn
cd backend
gunicorn "app:create_app()" -w 4 -b 0.0.0.0:5000

# Or with Docker (Dockerfile not included but straightforward)
```

---

## 🔒 Security Notes

- Passwords hashed with **bcrypt** (12 rounds)
- All protected routes require valid **JWT Bearer token**
- Admin routes additionally verify `role == "admin"` from DB
- Input validation on all POST endpoints

---

*Built with ❤️ using Flask · MongoDB · Scikit-learn*
