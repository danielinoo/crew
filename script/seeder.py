#!/usr/bin/env python3
"""
SQLAlchemy Seeder for Cruise Management System

This script seeds the database with sample data for all entities:
- Users (admin, customer, marketing)
- Customers
- Ships
- Destinations
- Places
- Itineraries
- Cruises
- Cabins
- Reservations
- Cabin Reservations
- Itinerary Destinations
- Departure/Arrivals
"""

import os
import string
import sys
from datetime import datetime, date, timedelta
from uuid import uuid4
import random
from geoalchemy2.shape import from_shape
from shapely.geometry import Point

from dotenv import load_dotenv

# Add the project root to the Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.database_manager import DatabaseManager
from database.database_types import DatabaseType
from utility.security import get_password_hash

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


class CruiseSeeder:
    """Main seeder class for the cruise management system"""
    
    # Constants for cruise types
    CRUISE_TYPE_FAMILY = "Per famiglia e bambini"
    CRUISE_TYPE_TRADITIONAL_HONEYMOON = "Luna di miele tradizionale"
    CRUISE_TYPE_FAMILY_GENERAL = "Per famiglia"
    CRUISE_TYPE_ALTERNATIVE_HONEYMOON = "Luna di miele alternativa"
    
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
        self.session = None
        
        # Storage for created entities (for referencing in relationships)
        self.users = []
        self.customers = []
        self.ships = []
        self.destinations = []
        self.places = []
        self.itineraries = []
        self.cruises = []
        self.cabins = []
        self.reservations = []
    
    def seed_all(self):
        """Seed all entities in the correct order"""
        print("🚢 Starting database seeding...")
        
        with self.db_manager.get_session() as session:
            self.session = session
            
            try:
                # Seed in dependency order
                self.seed_users()
                self.seed_customers()
                self.seed_ships()
                self.seed_destinations()
                self.seed_places()
                self.seed_itineraries()
                self.seed_cruises()
                self.seed_cabins()
                self.seed_reservations()
                self.seed_itinerary_destinations()
                self.seed_departure_arrivals()
                self.seed_cabin_reservations()
                
                session.commit()
                print("✅ Database seeding completed successfully!")
                
            except Exception as e:
                session.rollback()
                print(f"❌ Error during seeding: {str(e)}")
                raise
    
    def seed_users(self):
        """Seed users table with admin, customer, and marketing users"""
        print("👥 Seeding users...")
        
        users_data = [
            {
                "email": "admin@cruise.com",
                "password": get_password_hash("admin123"),
                "type_user": "admin"
            },
            {
                "email": "marketing@cruise.com", 
                "password": get_password_hash("marketing123"),
                "type_user": "marketing"
            },
            {
                "email": "john.doe@email.com",
                "password": get_password_hash("customer123"),
                "type_user": "customer"
            },
            {
                "email": "jane.smith@email.com",
                "password": get_password_hash("customer123"),
                "type_user": "customer"
            },
            {
                "email": "mike.johnson@email.com",
                "password": get_password_hash("customer123"),
                "type_user": "customer"
            },
            {
                "email": "sarah.wilson@email.com",
                "password": get_password_hash("customer123"),
                "type_user": "customer"
            },
            {
                "email": "david.brown@email.com",
                "password": get_password_hash("customer123"),
                "type_user": "customer"
            }
        ]
        
        for user_data in users_data:
            user = User(**user_data)
            self.session.add(user)
            self.users.append(user)
        
        self.session.flush()  # Get IDs without committing
        print(f"   ✓ Created {len(self.users)} users")
    
    def seed_customers(self):
        """Seed customers table linked to customer users"""
        print("🙋 Seeding customers...")
        
        # Get customer users (excluding admin and marketing)
        customer_users = [u for u in self.users if u.type_user == "customer"]
        
        customers_data = [
            {
                "name_customer": "John",
                "surname": "Doe",
                "date_birth": date(1985, 3, 15),
                "address_customer": "123 Main St, New York, NY"
            },
            {
                "name_customer": "Jane",
                "surname": "Smith",
                "date_birth": date(1990, 7, 22),
                "address_customer": "456 Oak Ave, Los Angeles, CA"
            },
            {
                "name_customer": "Mike",
                "surname": "Johnson",
                "date_birth": date(1988, 11, 8),
                "address_customer": "789 Pine Rd, Chicago, IL"
            },
            {
                "name_customer": "Sarah",
                "surname": "Wilson",
                "date_birth": date(1992, 5, 30),
                "address_customer": "321 Elm St, Miami, FL"
            },
            {
                "name_customer": "David",
                "surname": "Brown",
                "date_birth": date(1987, 9, 12),
                "address_customer": "654 Maple Dr, Seattle, WA"
            }
        ]
        
        for i, customer_data in enumerate(customers_data):
            customer = Customer(
                id=customer_users[i].id,
                **customer_data
            )
            self.session.add(customer)
            self.customers.append(customer)
        
        self.session.flush()
        print(f"   ✓ Created {len(self.customers)} customers")
    
    def seed_ships(self):
        """Seed ships table"""
        print("🚢 Seeding ships...")
        
        ships_data = [
            {"gradoconf": "5",
             "name_ship": "Bismarck"},  # Luxury ship
            {"gradoconf": "4",
             "name_ship": "Santa Maria"},  # Premium ship
            {"gradoconf": "3",
             "name_ship": "Mayflower"},  # Standard ship
            {"gradoconf": "4",
             "name_ship": "Queen Mary"},  # Premium ship
            {"gradoconf": "5",
             "name_ship": "Titanic"},  # Luxury ship
        ]
        
        for ship_data in ships_data:
            ship = Ship(**ship_data)
            self.session.add(ship)
            self.ships.append(ship)
        
        self.session.flush()
        print(f"   ✓ Created {len(self.ships)} ships")
    
    def seed_destinations(self):
        """Seed destinations table"""
        print("🌍 Seeding destinations...")
        
        destinations_data = [
            {
                "name_destination": "Caribbean Paradise",
                "continent": "North America",
                "location": ( -75.0, 18.0 ),
                "type_destination": "Divertente"
            },
            {
                "name_destination": "Mediterranean Romance",
                "continent": "Europe",
                "location": (14.6029, 40.6333),
                "type_destination": "Romantica"
            },
            {
                "name_destination": "Northern Lights Adventure",
                "continent": "Europe",
                "location": ( 18.9553, 69.6492 ),
                "type_destination": "Divertente"
            },
            {
                "name_destination": "Tropical Hawaiian Islands",
                "continent": "Oceania",
                "location": ( -157.8583, 21.3069 ),
                "type_destination": "Romantica"
            },
            {
                "name_destination": "Alaska Wilderness",
                "continent": "North America",
                "location": ( -134.4197, 58.3019 ),
                "type_destination": "Divertente"
            },
            {
                "name_destination": "Greek Islands Romance",
                "continent": "Europe",
                "location": ( 25.2797, 37.4453 ), 
                "type_destination": "Romantica"
            }
        ]
        
        for dest_data in destinations_data:
            lon, lat = dest_data.pop("location")  # estrae la tupla
            destination = Destination(
                **dest_data,
                location=from_shape(Point(lon, lat), srid=4326)  # crea la coordinata
            )
            self.session.add(destination)
            self.destinations.append(destination)
        
        self.session.flush()
        print(f"   ✓ Created {len(self.destinations)} destinations")
    
    def seed_places(self):
        """Seed places table linked to destinations"""
        print("📍 Seeding places...")
        
        places_by_destination = [
            # Caribbean Paradise
            ["Nassau", "Barbados", "St. Thomas", "Cozumel"],
            # Mediterranean Romance  
            ["Barcelona", "Rome", "Santorini", "Monaco"],
            # Northern Lights Adventure
            ["Bergen", "Geiranger", "Tromsø", "Stavanger"],
            # Tropical Hawaiian Islands
            ["Honolulu", "Maui", "Kauai", "Big Island"],
            # Alaska Wilderness
            ["Juneau", "Ketchikan", "Skagway", "Glacier Bay"],
            # Greek Islands Romance
            ["Mykonos", "Rhodes", "Crete", "Corfu"]
        ]
        
        for dest_idx, place_names in enumerate(places_by_destination):
            destination = self.destinations[dest_idx]
            for place_name in place_names:
                place = Place(
                    name_place=place_name,
                    destination_id=destination.id
                )
                self.session.add(place)
                self.places.append(place)
        
        self.session.flush()
        print(f"   ✓ Created {len(self.places)} places")
    
    def seed_itineraries(self):
        """Seed itineraries table"""
        print("🗺️ Seeding itineraries...")
        
        itineraries_data = [
            {"name_itinerary": "7-Day Caribbean Adventure"},
            {"name_itinerary": "10-Day Mediterranean Discovery"},
            {"name_itinerary": "12-Day Northern Lights Explorer"},
            {"name_itinerary": "8-Day Hawaiian Paradise"},
            {"name_itinerary": "14-Day Alaska Expedition"},
            {"name_itinerary": "9-Day Greek Islands Romance"}
        ]
        
        for itinerary_data in itineraries_data:
            itinerary = Itinerary(**itinerary_data)
            self.session.add(itinerary)
            self.itineraries.append(itinerary)
        
        self.session.flush()
        print(f"   ✓ Created {len(self.itineraries)} itineraries")
    
    def seed_cruises(self):
        """Seed cruises table"""
        print("🛳️ Seeding cruises...")
        
        base_date = datetime.now() + timedelta(days=30)  # Start cruises 30 days from now
        
        cruises_data = [
            {
                "name_cruise": "Caribbean Getaway",
                "date_start": base_date + timedelta(days=0),
                "date_end": base_date + timedelta(days=7),
                "type_cruise": self.CRUISE_TYPE_FAMILY,
                "ship_id": self.ships[0].id,
                "itinerary_id": self.itineraries[0].id
            },
            {
                "name_cruise": "Mediterranean Odyssey",
                "date_start": base_date + timedelta(days=10),
                "date_end": base_date + timedelta(days=20),
                "type_cruise": self.CRUISE_TYPE_TRADITIONAL_HONEYMOON,
                "ship_id": self.ships[1].id,
                "itinerary_id": self.itineraries[1].id
            },
            {
                "name_cruise": "Northern Lights Adventure",
                "date_start": base_date + timedelta(days=25),
                "date_end": base_date + timedelta(days=37),
                "type_cruise": self.CRUISE_TYPE_FAMILY_GENERAL,
                "ship_id": self.ships[2].id,
                "itinerary_id": self.itineraries[2].id
            },
            {
                "name_cruise": "Hawaiian Escape",
                "date_start": base_date + timedelta(days=40),
                "date_end": base_date + timedelta(days=48),
                "type_cruise": self.CRUISE_TYPE_ALTERNATIVE_HONEYMOON,
                "ship_id": self.ships[3].id,
                "itinerary_id": self.itineraries[3].id
            },
            {
                "name_cruise": "Panama Canal Cruise",
                "date_start": base_date + timedelta(days=55),
                "date_end": base_date + timedelta(days=69),
                "type_cruise": self.CRUISE_TYPE_FAMILY,
                "ship_id": self.ships[4].id,
                "itinerary_id": self.itineraries[4].id
            },
            {
                "name_cruise": "Transatlantic Crossing",
                "date_start": base_date + timedelta(days=75),
                "date_end": base_date + timedelta(days=84),
                "type_cruise": self.CRUISE_TYPE_TRADITIONAL_HONEYMOON,
                "ship_id": self.ships[0].id,
                "itinerary_id": self.itineraries[5].id
            }
        ]
        
        for cruise_data in cruises_data:
            cruise = Cruise(**cruise_data)
            self.session.add(cruise)
            self.cruises.append(cruise)
        
        self.session.flush()
        print(f"   ✓ Created {len(self.cruises)} cruises")
    
    def seed_cabins(self):
        """Seed cabins table for each ship"""
        print("🏠 Seeding cabins...")
        
        cabin_types = ["singola", "doppia", "famigliare"]
        cabin_places = {"singola": 1, "doppia": 2, "famigliare": 4}
        
        for ship in self.ships:
            # Create different cabin types for each ship
            for cabin_type in cabin_types:
                # Create 3-5 cabins of each type per ship
                for _ in range(random.randint(3, 5)):
                    cabin = Cabin(
                        type_cabin=cabin_type,
                        num_places=cabin_places[cabin_type],
                        ship_id=ship.id,
                        price =random.uniform(10, 300),
                        num = ''.join(random.choices(string.ascii_uppercase + string.digits, k=5))
                    )
                    self.session.add(cabin)
                    self.cabins.append(cabin)
        
        self.session.flush()
        print(f"   ✓ Created {len(self.cabins)} cabins")
    
    def seed_reservations(self):
        """Seed reservations table"""
        print("📝 Seeding reservations...")
        
        # Create 2-3 reservations per customer
        for customer in self.customers:
            num_reservations = random.randint(1, 2)
            selected_cruises = random.sample(self.cruises, min(num_reservations, len(self.cruises)))
            
            for cruise in selected_cruises:
                reservation = Reservation(
                    num_places=random.randint(1, 4),
                    customer_id=customer.id,
                    cruise_id=cruise.id
                )
                self.session.add(reservation)
                self.reservations.append(reservation)
        
        self.session.flush()
        print(f"   ✓ Created {len(self.reservations)} reservations")
    
    def seed_itinerary_destinations(self):
        """Seed itinerary-destination relationships"""
        print("🔗 Seeding itinerary-destination relationships...")
        
        # Map itineraries to destinations based on their themes
        itinerary_destination_mapping = [
            (0, [0]),  # Caribbean Adventure -> Caribbean Paradise
            (1, [1]),  # Mediterranean Discovery -> Mediterranean Romance
            (2, [2]),  # Northern Lights Explorer -> Northern Lights Adventure
            (3, [3]),  # Hawaiian Paradise -> Tropical Hawaiian Islands
            (4, [4]),  # Alaska Expedition -> Alaska Wilderness
            (5, [5]),  # Greek Islands Romance -> Greek Islands Romance
        ]
        
        for itinerary_idx, destination_indices in itinerary_destination_mapping:
            itinerary = self.itineraries[itinerary_idx]
            for dest_idx in destination_indices:
                destination = self.destinations[dest_idx]
                iti_des = ItiDes(
                    itinerary_id=itinerary.id,
                    destination_id=destination.id
                )
                self.session.add(iti_des)
        
        self.session.flush()
        print("   ✓ Created itinerary-destination relationships")
    
    def seed_departure_arrivals(self):
        """Seed departure and arrival information"""
        print("🚢 Seeding departure/arrival information...")
        
        for cruise in self.cruises:
            # Get destinations for this cruise's itinerary
            cruise_destinations = []
            for iti_des in cruise.itinerary.destination_associations:
                cruise_destinations.append(iti_des.destination)
            
            if cruise_destinations:
                # Create departure from first destination
                departure_dest = cruise_destinations[0]
                dep_arr = DepArr(
                    arrive=cruise.date_start,
                    departure=cruise.date_start,
                    cruise_id=cruise.id,
                    destination_id=departure_dest.id
                )
                self.session.add(dep_arr)
                
                # Create arrival at last destination (or same if only one)
                arrival_dest = cruise_destinations[-1] if len(cruise_destinations) > 1 else cruise_destinations[0]
                dep_arr = DepArr(
                    arrive=cruise.date_end,
                    departure=cruise.date_end,
                    cruise_id=cruise.id,
                    destination_id=arrival_dest.id
                )
                self.session.add(dep_arr)
        
        self.session.flush()
        print("   ✓ Created departure/arrival records")
    
    def seed_cabin_reservations(self):
        """Seed cabin reservation relationships"""
        print("🏠 Seeding cabin-reservation relationships...")
        
        for reservation in self.reservations:
            # Get cabins for the ship of this reservation's cruise
            cruise_ship_cabins = [c for c in self.cabins if c.ship_id == reservation.cruise.ship_id]
            
            if cruise_ship_cabins:
                # Select a random cabin that can accommodate the number of places
                suitable_cabins = [c for c in cruise_ship_cabins if c.num_places >= reservation.num_places]
                
                if suitable_cabins:
                    selected_cabin = random.choice(suitable_cabins)
                    cab_res = CabRes(
                        cabin_id=selected_cabin.id,
                        reservation_id=reservation.id,
                        price=random.random() * 100 
                    )
                    self.session.add(cab_res)
        
        self.session.flush()
        print("   ✓ Created cabin-reservation relationships")


def main():
    """Main function to run the seeder"""
    print("🚀 Initializing Cruise Management System Seeder")
    load_dotenv(dotenv_path=".env.test")
    
    # Initialize database manager
    db_manager = DatabaseManager()
    db_manager.initialize_connection(DatabaseType.POSTGRESQL)
    
    # Create and run seeder
    seeder = CruiseSeeder(db_manager)
    seeder.seed_all()
    
    print("\n🎉 Seeding process completed!")
    print("\nSeeded data summary:")
    print(f"   👥 Users: {len(seeder.users)}")
    print(f"   🙋 Customers: {len(seeder.customers)}")
    print(f"   🚢 Ships: {len(seeder.ships)}")
    print(f"   🌍 Destinations: {len(seeder.destinations)}")
    print(f"   📍 Places: {len(seeder.places)}")
    print(f"   🗺️  Itineraries: {len(seeder.itineraries)}")
    print(f"   🛳️  Cruises: {len(seeder.cruises)}")
    print(f"   🏠 Cabins: {len(seeder.cabins)}")
    print(f"   📝 Reservations: {len(seeder.reservations)}")


if __name__ == "__main__":
    main()
