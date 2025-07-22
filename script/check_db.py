#!/usr/bin/env python3
"""
Database validation script for the cruise management system.
This script checks what data currently exists in the database.
"""

import os
import sys

# Add the project root to the Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.database_manager import DatabaseManager
from database.database_types import DatabaseType

# Import all models
from models.user import User
from models.customer import Customer
from models.ship import Ship
from models.destination import Destination
from models.place import Place
from models.itinerary import Itinerary
from models.cruise import Cruise
from models.cabins import Cabin
from models.reservation import Reservation
from models.cab_res import CabRes
from models.iti_des import ItiDes
from models.dep_arr import DepArr


def check_database_content():
    """Check what data exists in the database"""
    print("🔍 Checking database content...")
    
    # Initialize database manager
    db_manager = DatabaseManager()
    db_manager.initialize_connection(DatabaseType.POSTGRESQL)
    
    with db_manager.get_session() as session:
        # Count records in each table
        tables_and_models = [
            ("Users", User),
            ("Customers", Customer),
            ("Ships", Ship),
            ("Destinations", Destination),
            ("Places", Place),
            ("Itineraries", Itinerary),
            ("Cruises", Cruise),
            ("Cabins", Cabin),
            ("Reservations", Reservation),
            ("Cabin Reservations", CabRes),
            ("Itinerary Destinations", ItiDes),
            ("Departure/Arrivals", DepArr),
        ]
        
        print("\n📊 Database Content Summary:")
        print("=" * 50)
        
        total_records = 0
        for table_name, model_class in tables_and_models:
            try:
                count = session.query(model_class).count()
                total_records += count
                print(f"{table_name:25} | {count:5} records")
            except Exception as e:
                print(f"{table_name:25} | ERROR: {str(e)}")
        
        print("=" * 50)
        print(f"{'TOTAL':25} | {total_records:5} records")
        
        if total_records == 0:
            print("\n⚠️  Database appears to be empty.")
            print("💡 Run the seeder script to populate with sample data:")
            print("   python3 script/setup_and_seed.py")
        else:
            print(f"\n✅ Database contains {total_records} total records.")
            
            # Show sample users if any exist
            users = session.query(User).limit(3).all()
            if users:
                print("\n👥 Sample Users:")
                for user in users:
                    print(f"   - {user.email} ({user.type_user})")


if __name__ == "__main__":
    check_database_content()
