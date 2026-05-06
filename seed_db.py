"""
Seed Script – populates MongoDB with demo data
Run: python seed_db.py [--mongo-uri <uri>]
"""

import argparse, os
from datetime import datetime
from pymongo import MongoClient
import bcrypt

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/parkingsystem")


def seed(mongo_uri: str):
    client = MongoClient(mongo_uri)
    db = client.get_default_database()

    print("🌱 Seeding database...")

    # Drop existing data
    for col in ["users", "parking_locations", "parking_slots", "bookings", "historical_data"]:
        db[col].drop()
        print(f"   Dropped {col}")

    # ── Admin user ────────────────────────────────────────────────────────────
    admin_pw = bcrypt.hashpw(b"admin123", bcrypt.gensalt()).decode()
    db.users.insert_many([
        {
            "name": "Admin User", "email": "admin@parking.com",
            "password_hash": admin_pw, "phone": "9000000000",
            "vehicle_number": "ADMIN01", "role": "admin",
            "created_at": datetime.utcnow(), "is_active": True,
        },
        {
            "name": "John Doe", "email": "john@example.com",
            "password_hash": bcrypt.hashpw(b"user123", bcrypt.gensalt()).decode(),
            "phone": "9876543210", "vehicle_number": "TN01AB1234",
            "role": "user", "created_at": datetime.utcnow(), "is_active": True,
        },
    ])
    print("   ✅ Users created  (admin@parking.com / admin123,  john@example.com / user123)")

    # ── Locations ─────────────────────────────────────────────────────────────
    locations = [
        {
            "name": "Central Mall Parking", "address": "12 MG Road, Chennai",
            "lat": 13.0827, "lng": 80.2707, "total_slots": 60, "floors": 3,
            "image_url": "https://images.unsplash.com/photo-1506521781263-d8422e82f27a?w=600",
            "amenities": ["CCTV", "EV Charging", "Security Guard", "24/7 Access"],
            "created_at": datetime.utcnow(), "is_active": True,
        },
        {
            "name": "Metro Station Parking", "address": "Anna Nagar, Chennai",
            "lat": 13.0850, "lng": 80.2101, "total_slots": 40, "floors": 2,
            "image_url": "https://images.unsplash.com/photo-1567954970774-58d6aa6c50dc?w=600",
            "amenities": ["CCTV", "Covered Parking", "Bike Slots"],
            "created_at": datetime.utcnow(), "is_active": True,
        },
        {
            "name": "Tech Park Parking", "address": "Tidel Park, Taramani",
            "lat": 12.9926, "lng": 80.2501, "total_slots": 80, "floors": 4,
            "image_url": "https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=600",
            "amenities": ["EV Charging", "CCTV", "Valet", "Wifi"],
            "created_at": datetime.utcnow(), "is_active": True,
        },
    ]
    loc_result = db.parking_locations.insert_many(locations)
    print(f"   ✅ {len(locations)} locations created")

    # ── Slots ─────────────────────────────────────────────────────────────────
    import random
    random.seed(99)
    slot_docs = []
    for loc_id, loc in zip(loc_result.inserted_ids, locations):
        floors = loc["floors"]
        per_floor = loc["total_slots"] // floors
        for fl in range(1, floors + 1):
            for num in range(1, per_floor + 1):
                slot_type = "regular"
                if num <= 2:
                    slot_type = "handicap"
                elif num == per_floor:
                    slot_type = "ev"
                status = random.choices(
                    ["available", "booked", "occupied"], weights=[60, 20, 20]
                )[0]
                slot_docs.append({
                    "location_id": str(loc_id),
                    "slot_number": f"{chr(64 + fl)}-{num:02d}",
                    "floor": fl,
                    "slot_type": slot_type,
                    "status": status,
                    "current_booking_id": None,
                    "last_updated": datetime.utcnow(),
                })
    db.parking_slots.insert_many(slot_docs)
    print(f"   ✅ {len(slot_docs)} parking slots created")

    client.close()
    print("\n✅ Seeding complete!")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--mongo-uri", default=MONGO_URI)
    args = parser.parse_args()
    seed(args.mongo_uri)
