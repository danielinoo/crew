#!/usr/bin/env python3
"""
Combined database setup and seeding script for the cruise management system.
This script will:
1. Create all database tables
2. Seed the database with sample data
"""

import os
import sys

# Add the project root to the Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.database_manager import DatabaseManager
from database.database_types import DatabaseType
from script.seeder import CruiseSeeder


def main():
    """Main function to setup and seed the database"""
    print("🚀 Starting database setup and seeding process...")
    
    # Initialize database manager
    db_manager = DatabaseManager()
    db_manager.initialize_connection(DatabaseType.POSTGRESQL)
    
    # Step 1: Create tables
    print("\n🔧 Step 1: Creating database tables...")
    db_manager.create_tables()
    print("✅ Database tables created successfully!")
    
    # Step 2: Seed data
    print("\n🌱 Step 2: Seeding database with sample data...")
    seeder = CruiseSeeder(db_manager)
    seeder.seed_all()
    
    print("\n🎉 Database setup and seeding completed successfully!")


if __name__ == "__main__":
    main()
