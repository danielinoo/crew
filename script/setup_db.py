#!/usr/bin/env python3
"""
Database setup script for the cruise management system.
This script creates all database tables before running the seeder.
"""

import os
import sys

# Add the project root to the Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.database_manager import DatabaseManager
from database.database_types import DatabaseType


def setup_database():
    """Create all database tables"""
    print("🔧 Setting up database tables...")
    
    # Initialize database manager
    db_manager = DatabaseManager()
    db_manager.initialize_connection(DatabaseType.POSTGRESQL)
    
    # Create all tables
    db_manager.create_tables()
    
    print("✅ Database tables created successfully!")


if __name__ == "__main__":
    setup_database()
