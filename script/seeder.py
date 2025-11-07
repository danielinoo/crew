# #!/usr/bin/env python3
# """
# SQLAlchemy Seeder for Cruise Management System

# This script seeds the database with sample data for all entities:
# - Users (admin, customer, marketing)
# - Customers
# - Ships
# - Destinations
# - Places
# - Itineraries
# - Cruises
# - Cabins
# - Reservations
# - Cabin Reservations
# - Itinerary Destinations
# - Departure/Arrivals
# """

# import os
# import string
# import sys
# from datetime import datetime, date, timedelta
# from uuid import uuid4
# import random
# from geoalchemy2.shape import from_shape
# from shapely.geometry import Point

# from dotenv import load_dotenv

# from img_storage import  store_image
# sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# from database.database_manager import DatabaseManager
# from database.database_types import DatabaseType
# from utility.security import get_password_hash

# # Import all models
# from models.user import User
# from models.customer import Customer
# from models.ship import Ship
# from models.destination import Destination
# from models.place import Place
# from models.itinerary import Itinerary
# from models.cruise import Cruise
# from models.cabins import Cabin
# from models.reservation import Reservation
# from models.cab_res import CabRes
# from models.iti_des import ItiDes
# from models.dep_arr import DepArr


# class CruiseSeeder:
#     """Main seeder class for the cruise management system"""
    
#     # Constants for cruise types
#     CRUISE_TYPE_FAMILY = "Per famiglia e bambini"
#     CRUISE_TYPE_TRADITIONAL_HONEYMOON = "Luna di miele tradizionale"
#     CRUISE_TYPE_FAMILY_GENERAL = "Per famiglia"
#     CRUISE_TYPE_ALTERNATIVE_HONEYMOON = "Luna di miele alternativa"
    
#     def __init__(self, db_manager: DatabaseManager):
#         self.db_manager = db_manager
#         self.session = None
        
#         # Storage for created entities (for referencing in relationships)
#         self.users = []
#         self.customers = []
#         self.ships = []
#         self.destinations = []
#         self.places = []
#         self.itineraries = []
#         self.cruises = []
#         self.cabins = []
#         self.reservations = []
    
#     def seed_all(self):
#         """Seed all entities in the correct order"""
#         print("🚢 Starting database seeding...")
        
#         with self.db_manager.get_session() as session:
#             self.session = session
            
#             try:
#                 # Seed in dependency order
#                 self.seed_users()
#                 self.seed_customers()
#                 self.seed_ships()
#                 self.seed_destinations()
#                 self.seed_places()
#                 self.seed_itineraries()
#                 self.seed_cruises()
#                 self.seed_cabins()
#                 self.seed_reservations()
#                 self.seed_itinerary_destinations()
#                 self.seed_departure_arrivals()
#                 self.seed_cabin_reservations()
                
#                 session.commit()
#                 print("✅ Database seeding completed successfully!")
                
#             except Exception as e:
#                 session.rollback()
#                 print(f"❌ Error during seeding: {str(e)}")
#                 raise
    
#     def seed_users(self):
#         """Seed users table with admin, customer, and marketing users"""
#         print("👥 Seeding users...")
        
#         users_data = [
#             {
#                 "email": "admin@cruise.com",
#                 "password": get_password_hash("admin123"),
#                 "type_user": "admin"
#             },
#             {
#                 "email": "marketing@cruise.com", 
#                 "password": get_password_hash("marketing123"),
#                 "type_user": "marketing"
#             },
#             {
#                 "email": "john.doe@email.com",
#                 "password": get_password_hash("customer123"),
#                 "type_user": "customer"
#             },
#             {
#                 "email": "jane.smith@email.com",
#                 "password": get_password_hash("customer123"),
#                 "type_user": "customer"
#             },
#             {
#                 "email": "mike.johnson@email.com",
#                 "password": get_password_hash("customer123"),
#                 "type_user": "customer"
#             },
#             {
#                 "email": "sarah.wilson@email.com",
#                 "password": get_password_hash("customer123"),
#                 "type_user": "customer"
#             },
#             {
#                 "email": "david.brown@email.com",
#                 "password": get_password_hash("customer123"),
#                 "type_user": "customer"
#             }
#         ]
        
#         for user_data in users_data:
#             user = User(**user_data)
#             self.session.add(user)
#             self.users.append(user)
        
#         self.session.flush()  # Get IDs without committing
#         print(f"   ✓ Created {len(self.users)} users")
    
#     def seed_customers(self):
#         """Seed customers table linked to customer users"""
#         print("🙋 Seeding customers...")
        
#         # Get customer users (excluding admin and marketing)
#         customer_users = [u for u in self.users if u.type_user == "customer"]
        
#         customers_data = [
#             {
#                 "name_customer": "John",
#                 "surname": "Doe",
#                 "date_birth": date(1985, 3, 15),
#                 "address_customer": "123 Main St, New York, NY"
#             },
#             {
#                 "name_customer": "Jane",
#                 "surname": "Smith",
#                 "date_birth": date(1990, 7, 22),
#                 "address_customer": "456 Oak Ave, Los Angeles, CA"
#             },
#             {
#                 "name_customer": "Mike",
#                 "surname": "Johnson",
#                 "date_birth": date(1988, 11, 8),
#                 "address_customer": "789 Pine Rd, Chicago, IL"
#             },
#             {
#                 "name_customer": "Sarah",
#                 "surname": "Wilson",
#                 "date_birth": date(1992, 5, 30),
#                 "address_customer": "321 Elm St, Miami, FL"
#             },
#             {
#                 "name_customer": "David",
#                 "surname": "Brown",
#                 "date_birth": date(1987, 9, 12),
#                 "address_customer": "654 Maple Dr, Seattle, WA"
#             }
#         ]
        
#         for i, customer_data in enumerate(customers_data):
#             customer = Customer(
#                 id=customer_users[i].id,
#                 **customer_data
#             )
#             self.session.add(customer)
#             self.customers.append(customer)
        
#         self.session.flush()
#         print(f"   ✓ Created {len(self.customers)} customers")
    
#     def seed_ships(self):
#         """Seed ships table"""
#         print("🚢 Seeding ships...")
        
#         ships_data = [
#             {"gradoconf": "5",
#              "name_ship": "Bismarck"},  # Luxury ship
#             {"gradoconf": "4",
#              "name_ship": "Santa Maria"},  # Premium ship
#             {"gradoconf": "3",
#              "name_ship": "Mayflower"},  # Standard ship
#             {"gradoconf": "4",
#              "name_ship": "Queen Mary"},  # Premium ship
#             {"gradoconf": "5",
#              "name_ship": "Titanic"},  # Luxury ship
#         ]
        
#         for ship_data in ships_data:
#             ship = Ship(**ship_data)
#             self.session.add(ship)
#             self.ships.append(ship)
        
#         self.session.flush()
#         print(f"   ✓ Created {len(self.ships)} ships")
    
#     def seed_destinations(self):
#         """Seed destinations table"""
#         print("🌍 Seeding destinations...")

#         image_links = {
#         "Caribbean Paradise": "https://images.unsplash.com/photo-1655299417498-52f3a304c2a4?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8Mnx8Y2FyYWliaXxlbnwwfHwwfHx8MA%3D%3D&auto=format&fit=crop&q=60&w=500",
#         "Mediterranean Romance": "https://images.unsplash.com/photo-1592396355679-1e2a094e8bf1?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8N3x8bWVkaXRlcnJhbmVhbnxlbnwwfHwwfHx8MA%3D%3D&auto=format&fit=crop&q=60&w=500",
#         "Northern Lights Adventure": "https://images.unsplash.com/photo-1475066392170-59d55d96fe51?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8Nnx8bm9ydmVnaWF8ZW58MHx8MHx8fDA%3D&auto=format&fit=crop&q=60&w=500",
#         "Tropical Hawaiian Islands": "https://images.unsplash.com/photo-1598135753163-6167c1a1ad65?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8M3x8aGF3YWlpfGVufDB8fDB8fHww&auto=format&fit=crop&q=60&w=500",
#         "Alaska Wilderness": "https://images.unsplash.com/photo-1597800235425-ef23b8bcdffd?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8MTF8fGFsYXNrYXxlbnwwfHwwfHx8MA%3D%3D&auto=format&fit=crop&q=60&w=500",
#         "Greek Islands Romance": "https://images.unsplash.com/photo-1601836743857-4d1e6da20a32?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8M3x8Z3JlZWslMjBpc2xhbmRzfGVufDB8fDB8fHww&auto=format&fit=crop&q=60&w=500"
#     }
        
#         destinations_data = [
#             {
#                 "name_destination": "Caribbean Paradise",
#                 "continent": "North America",
#                 "location": ( -75.0, 18.0 ),
#                 "type_destination": "Divertente",
#                 #"img_url": None
#             },
#             {
#                 "name_destination": "Mediterranean Romance",
#                 "continent": "Europe",
#                 "location": (14.6029, 40.6333),
#                 "type_destination": "Romantica",
#                 #"img_url": None
#             },
#             {
#                 "name_destination": "Northern Lights Adventure",
#                 "continent": "Europe",
#                 "location": ( 18.9553, 69.6492 ),
#                 "type_destination": "Divertente",
#                 #"img_url": None
#             },
#             {
#                 "name_destination": "Tropical Hawaiian Islands",
#                 "continent": "Oceania",
#                 "location": ( -157.8583, 21.3069 ),
#                 "type_destination": "Romantica",
#                 #"img_url": None
#             },
#             {
#                 "name_destination": "Alaska Wilderness",
#                 "continent": "North America",
#                 "location": ( -134.4197, 58.3019 ),
#                 "type_destination": "Divertente",
#                 #"img_url": None
#             },
#             {
#                 "name_destination": "Greek Islands Romance",
#                 "continent": "Europe",
#                 "location": ( 25.2797, 37.4453 ), 
#                 "type_destination": "Romantica",
#                 #"img_url": None
#             }
#         ]
        
#         for dest_data in destinations_data:
#             dest_name = dest_data["name_destination"]
#             lon, lat = dest_data.pop("location")  # estrae la tupla
#             destination = Destination(
#                 **dest_data,
#                 location=from_shape(Point(lon, lat), srid=4326)  # crea la coordinata
#             )
#             self.session.add(destination)
#             self.session.flush()  # serve per avere destination.id subito
#             self.destinations.append(destination)

#             remote_img_url = image_links.get(dest_name)
#             if remote_img_url:
#                 local_path = store_image("destinations", str(destination.id), remote_img_url)
#                 destination.img_url = local_path  # salva path locale nel DB

#         self.session.flush()
#         print(f"   ✓ Created {len(self.destinations)} destinations")
    
 
#     def seed_places(self):
#         """Seed places table linked to destinations"""
#         print("📍 Seeding places...")

#         image_links = {
#             # Caribbean Paradise
#             "Nassau": "https://images.unsplash.com/photo-1641139404177-bd806ce296bc?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8M3x8bmFzc2F1JTIwYmFoYW1hc3xlbnwwfHwwfHx8MA%3D%3D&auto=format&fit=crop&q=60&w=500",
#             "Barbados": "https://images.unsplash.com/photo-1636532975297-1a2385782f4e?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8N3x8YmFyYmFkb3N8ZW58MHx8MHx8fDA%3D&auto=format&fit=crop&q=60&w=500",
#             "St. Thomas": "https://images.unsplash.com/photo-1572581811237-2657435cff78?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8M3x8c3QuJTIwdGhvbWFzfGVufDB8fDB8fHww&auto=format&fit=crop&q=60&w=500",
#             "Cozumel": "https://images.unsplash.com/photo-1579493933703-70473cdf84f8?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8M3x8Y296dW1lbHxlbnwwfHwwfHx8MA%3D%3D&auto=format&fit=crop&q=60&w=500",
#             # Mediterranean Romance
#             "Barcelona": "https://images.unsplash.com/photo-1583422409516-2895a77efded?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8Mnx8YmFyY2Vsb25hfGVufDB8fDB8fHww&auto=format&fit=crop&q=60&w=500",
#             "Rome": "https://images.unsplash.com/photo-1529260830199-42c24126f198?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8OHx8cm9tZXxlbnwwfHwwfHx8MA%3D%3D&auto=format&fit=crop&q=60&w=500",
#             "Santorini": "https://images.unsplash.com/photo-1580502304784-8985b7eb7260?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8M3x8c2FudG9yaW5pfGVufDB8fDB8fHww&auto=format&fit=crop&q=60&w=500",
#             "Monaco": "https://images.unsplash.com/photo-1631173384995-a790ddf8c532?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8MTR8fG1vbmFjbyUyMGhhcmJvdXJ8ZW58MHx8MHx8fDA%3D&auto=format&fit=crop&q=60&w=500",
#             # Northern Lights Adventure
#             "Bergen": "https://images.unsplash.com/photo-1544085311-11a028465b03?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8Mnx8YmVyZ2VuJTIwbm9yd2F5fGVufDB8fDB8fHww&auto=format&fit=crop&q=60&w=500",
#             "Geiranger": "https://images.unsplash.com/photo-1598264583413-93a41bd53046?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8M3x8Z2VpcmFuZ2VyfGVufDB8fDB8fHww&auto=format&fit=crop&q=60&w=500",
#             "Tromsø": "https://images.unsplash.com/photo-1547987922-84cb5d854c26?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8MTB8fFRyb21zJUMzJUI4fGVufDB8fDB8fHww&auto=format&fit=crop&q=60&w=500",
#             "Stavanger": "https://images.unsplash.com/photo-1582073389612-c18eb815b0e6?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8MjJ8fFN0YXZhbmdlcnxlbnwwfHwwfHx8MA%3D%3D&auto=format&fit=crop&q=60&w=500",
#             # Tropical Hawaiian Islands
#             "Honolulu": "https://images.unsplash.com/photo-1573992554018-83e7853bd45f?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8M3x8aG9ub2x1bHV8ZW58MHx8MHx8fDA%3D&auto=format&fit=crop&q=60&w=500",
#             "Maui": "https://images.unsplash.com/photo-1547537069-537b37a02069?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8Mnx8bWF1aXxlbnwwfHwwfHx8MA%3D%3D&auto=format&fit=crop&q=60&w=500",
#             "Kauai": "https://images.unsplash.com/photo-1553301139-3c610dd5b1cb?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8MTJ8fGthdWFpfGVufDB8fDB8fHww&auto=format&fit=crop&q=60&w=500",
#             "Big Island": "https://images.unsplash.com/photo-1682839489584-73b933f71b88?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8MjB8fGJpZyUyMGlzbGFuZCUyMGhhd2FpaXxlbnwwfHwwfHx8MA%3D%3D&auto=format&fit=crop&q=60&w=500",
#             # Alaska Wilderness
#             "Juneau": "https://images.unsplash.com/photo-1574874066390-e885b0dabad9?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8M3x8SnVuZWF1fGVufDB8fDB8fHww&auto=format&fit=crop&q=60&w=500",
#             "Ketchikan": "https://images.unsplash.com/photo-1530888614370-0fc755ea9a68?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8Nnx8S2V0Y2hpa2FufGVufDB8fDB8fHww&auto=format&fit=crop&q=60&w=500",
#             "Skagway": "https://images.unsplash.com/photo-1697137722832-e4415657ad3e?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8Mjh8fFNrYWd3YXl8ZW58MHx8MHx8fDA%3D&auto=format&fit=crop&q=60&w=500",
#             "Glacier Bay": "https://images.unsplash.com/photo-1549402214-3259d82d37b9?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8Mnx8R2xhY2llciUyMEJheXxlbnwwfHwwfHx8MA%3D%3D&auto=format&fit=crop&q=60&w=500",
#             # Greek Islands Romance
#             "Mykonos": "https://images.unsplash.com/photo-1560703650-ef3e0f254ae0?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8MjR8fE15a29ub3N8ZW58MHx8MHx8fDA%3D&auto=format&fit=crop&q=60&w=500",
#             "Rhodes": "https://images.unsplash.com/photo-1588796503044-0a7c50edbd12?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8M3x8UmhvZGVzfGVufDB8fDB8fHww&auto=format&fit=crop&q=60&w=500",
#             "Crete": "https://images.unsplash.com/photo-1627308072164-61d3d9e3eb58?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8Mnx8Y3JldGUlMjBpc2xhbmR8ZW58MHx8MHx8fDA%3D&auto=format&fit=crop&q=60&w=500",
#             "Corfu": "https://images.unsplash.com/photo-1500198894528-3819de6ad916?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8Mnx8Y29yZiVDMyVCOXxlbnwwfHwwfHx8MA%3D%3D&auto=format&fit=crop&q=60&w=500",
#         }
        
#         places_by_destination = [
#             # Caribbean Paradise
#             ["Nassau", "Barbados", "St. Thomas", "Cozumel"],
#             # Mediterranean Romance  
#             ["Barcelona", "Rome", "Santorini", "Monaco"],
#             # Northern Lights Adventure
#             ["Bergen", "Geiranger", "Tromsø", "Stavanger"],
#             # Tropical Hawaiian Islands
#             ["Honolulu", "Maui", "Kauai", "Big Island"],
#             # Alaska Wilderness
#             ["Juneau", "Ketchikan", "Skagway", "Glacier Bay"],
#             # Greek Islands Romance
#             ["Mykonos", "Rhodes", "Crete", "Corfu"]
#         ]
        
#         for dest_idx, place_names in enumerate(places_by_destination):

#             destination = self.destinations[dest_idx]
#             for place_name in place_names:
#                 place = Place(
#                     name_place=place_name,
#                     destination_id=destination.id
#                 )
#                 self.session.add(place)
#                 self.session.flush()
#                 self.places.append(place)

#                 remote_img_url = image_links.get(place_name)
#                 if remote_img_url:
#                     local_path = store_image("places", str(place.id), remote_img_url)
#                     place.img_url = local_path
        
#         self.session.flush()
#         print(f"   ✓ Created {len(self.places)} places")
    
#     def seed_itineraries(self):
#         """Seed itineraries table"""
#         print("🗺️ Seeding itineraries...")
        
#         itineraries_data = [
#             {"name_itinerary": "7-Day Caribbean Adventure"},
#             {"name_itinerary": "10-Day Mediterranean Discovery"},
#             {"name_itinerary": "12-Day Northern Lights Explorer"},
#             {"name_itinerary": "8-Day Hawaiian Paradise"},
#             {"name_itinerary": "14-Day Alaska Expedition"},
#             {"name_itinerary": "9-Day Greek Islands Romance"}
#         ]
        
#         for itinerary_data in itineraries_data:
#             itinerary = Itinerary(**itinerary_data)
#             self.session.add(itinerary)
#             self.itineraries.append(itinerary)
        
#         self.session.flush()
#         print(f"   ✓ Created {len(self.itineraries)} itineraries")
    
#     def seed_cruises(self):
#         """Seed cruises table"""
#         print("🛳️ Seeding cruises...")

#         image_links = {
#             "Caribbean Getaway": "https://images.unsplash.com/photo-1599640842225-85d111c60e6b?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8NHx8Y3J1aXNlfGVufDB8fDB8fHww&auto=format&fit=crop&q=60&w=500",
#             "Mediterranean Odyssey": "https://images.unsplash.com/photo-1729253980009-11d209745cfa?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8MjR8fG1lZGl0ZXJyYW5lYW4lMjBjcnVpc2V8ZW58MHx8MHx8fDA%3D&auto=format&fit=crop&q=60&w=500",
#             "Northern Lights Adventure": "https://images.unsplash.com/photo-1655916462555-adc309c8e919?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8NDB8fEdlaXJhbmdlcnxlbnwwfHwwfHx8MA%3D%3D&auto=format&fit=crop&q=60&w=500",
#             "Hawaiian Escape": "https://images.unsplash.com/photo-1579972395339-88d24bbbd7c4?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8NDZ8fGhhd2FpaSUyMGNydWlzZXxlbnwwfHwwfHx8MA%3D%3D&auto=format&fit=crop&q=60&w=500",
#             "Panama Canal Cruise": "https://images.unsplash.com/photo-1572957424485-4afac5b029a9?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8MjJ8fGFsYXNrYSUyMGNydWlzZXxlbnwwfHwwfHx8MA%3D%3D&auto=format&fit=crop&q=60&w=500",
#             "Transatlantic Crossing": "https://images.unsplash.com/photo-1554254648-2d58a1bc3fd5?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8M3x8Y3J1aXNlfGVufDB8fDB8fHww&auto=format&fit=crop&q=60&w=500",
#         }

#         base_date = datetime.now() + timedelta(days=30)
#         cruises_data = [
#             {
#                 "name_cruise": "Caribbean Getaway",
#                 "date_start": base_date + timedelta(days=0),
#                 "date_end": base_date + timedelta(days=7),
#                 "type_cruise": self.CRUISE_TYPE_FAMILY,
#                 "ship_id": self.ships[0].id,
#                 "itinerary_id": self.itineraries[0].id
#             },
#             {
#                 "name_cruise": "Mediterranean Odyssey",
#                 "date_start": base_date + timedelta(days=10),
#                 "date_end": base_date + timedelta(days=20),
#                 "type_cruise": self.CRUISE_TYPE_TRADITIONAL_HONEYMOON,
#                 "ship_id": self.ships[1].id,
#                 "itinerary_id": self.itineraries[1].id
#             },
#             {
#                 "name_cruise": "Northern Lights Adventure",
#                 "date_start": base_date + timedelta(days=25),
#                 "date_end": base_date + timedelta(days=37),
#                 "type_cruise": self.CRUISE_TYPE_FAMILY_GENERAL,
#                 "ship_id": self.ships[2].id,
#                 "itinerary_id": self.itineraries[2].id
#             },
#             {
#                 "name_cruise": "Hawaiian Escape",
#                 "date_start": base_date + timedelta(days=40),
#                 "date_end": base_date + timedelta(days=48),
#                 "type_cruise": self.CRUISE_TYPE_ALTERNATIVE_HONEYMOON,
#                 "ship_id": self.ships[3].id,
#                 "itinerary_id": self.itineraries[3].id
#             },
#             {
#                 "name_cruise": "Panama Canal Cruise",
#                 "date_start": base_date + timedelta(days=55),
#                 "date_end": base_date + timedelta(days=69),
#                 "type_cruise": self.CRUISE_TYPE_FAMILY,
#                 "ship_id": self.ships[4].id,
#                 "itinerary_id": self.itineraries[4].id
#             },
#             {
#                 "name_cruise": "Transatlantic Crossing",
#                 "date_start": base_date + timedelta(days=75),
#                 "date_end": base_date + timedelta(days=84),
#                 "type_cruise": self.CRUISE_TYPE_TRADITIONAL_HONEYMOON,
#                 "ship_id": self.ships[0].id,
#                 "itinerary_id": self.itineraries[5].id
#             }
#         ]

#         for cruise_data in cruises_data:
#             cruise = Cruise(**cruise_data)
#             self.session.add(cruise)
#             self.session.flush()
#             self.cruises.append(cruise)

#             # Scarica immagine locale
#             remote_img_url = image_links.get(cruise.name_cruise)
#             if remote_img_url:
#                 local_path = store_image("cruises", str(cruise.id), remote_img_url)
#                 cruise.img_url = local_path

#         self.session.flush()
#         print(f"   ✓ Created {len(self.cruises)} cruises")

#     def seed_cabins(self):
#         """Seed cabins table for each ship"""
#         print("🏠 Seeding cabins...")
        
#         cabin_types = ["singola", "doppia", "famigliare"]
#         cabin_places = {"singola": 1, "doppia": 2, "famigliare": 4}
        
#         for ship in self.ships:
#             # Create different cabin types for each ship
#             for cabin_type in cabin_types:
#                 # Create 3-5 cabins of each type per ship
#                 for _ in range(random.randint(3, 5)):
#                     cabin = Cabin(
#                         type_cabin=cabin_type,
#                         num_places=cabin_places[cabin_type],
#                         ship_id=ship.id,
#                         price =random.uniform(10, 300),
#                         num = ''.join(random.choices(string.ascii_uppercase + string.digits, k=5))
#                     )
#                     self.session.add(cabin)
#                     self.cabins.append(cabin)
        
#         self.session.flush()
#         print(f"   ✓ Created {len(self.cabins)} cabins")
    
#     def seed_reservations(self):
#         """Seed reservations table"""
#         print("📝 Seeding reservations...")
        
#         # Create 2-3 reservations per customer
#         for customer in self.customers:
#             num_reservations = random.randint(1, 2)
#             selected_cruises = random.sample(self.cruises, min(num_reservations, len(self.cruises)))
            
#             for cruise in selected_cruises:
#                 reservation = Reservation(
#                     num_places=random.randint(1, 4),
#                     customer_id=customer.id,
#                     cruise_id=cruise.id
#                 )
#                 self.session.add(reservation)
#                 self.reservations.append(reservation)
        
#         self.session.flush()
#         print(f"   ✓ Created {len(self.reservations)} reservations")
    
#     def seed_itinerary_destinations(self):
#         """Seed itinerary-destination relationships"""
#         print("🔗 Seeding itinerary-destination relationships...")
        
#         # Map itineraries to destinations based on their themes
#         itinerary_destination_mapping = [
#             (0, [0]),  # Caribbean Adventure -> Caribbean Paradise
#             (1, [1]),  # Mediterranean Discovery -> Mediterranean Romance
#             (2, [2]),  # Northern Lights Explorer -> Northern Lights Adventure
#             (3, [3]),  # Hawaiian Paradise -> Tropical Hawaiian Islands
#             (4, [4]),  # Alaska Expedition -> Alaska Wilderness
#             (5, [5]),  # Greek Islands Romance -> Greek Islands Romance
#         ]
        
#         for itinerary_idx, destination_indices in itinerary_destination_mapping:
#             itinerary = self.itineraries[itinerary_idx]
#             for dest_idx in destination_indices:
#                 destination = self.destinations[dest_idx]
#                 iti_des = ItiDes(
#                     itinerary_id=itinerary.id,
#                     destination_id=destination.id
#                 )
#                 self.session.add(iti_des)
        
#         self.session.flush()
#         print("   ✓ Created itinerary-destination relationships")
    
#     def seed_departure_arrivals(self):
#         """Seed departure and arrival information"""
#         print("🚢 Seeding departure/arrival information...")
        
#         for cruise in self.cruises:
#             # Get destinations for this cruise's itinerary
#             cruise_destinations = []
#             for iti_des in cruise.itinerary.destination_associations:
#                 cruise_destinations.append(iti_des.destination)
            
#             if cruise_destinations:
#                 # Create departure from first destination
#                 departure_dest = cruise_destinations[0]
#                 dep_arr = DepArr(
#                     arrive=cruise.date_start,
#                     departure=cruise.date_start,
#                     cruise_id=cruise.id,
#                     destination_id=departure_dest.id
#                 )
#                 self.session.add(dep_arr)
                
#                 # Create arrival at last destination (or same if only one)
#                 arrival_dest = cruise_destinations[-1] if len(cruise_destinations) > 1 else cruise_destinations[0]
#                 dep_arr = DepArr(
#                     arrive=cruise.date_end,
#                     departure=cruise.date_end,
#                     cruise_id=cruise.id,
#                     destination_id=arrival_dest.id
#                 )
#                 self.session.add(dep_arr)
        
#         self.session.flush()
#         print("   ✓ Created departure/arrival records")
    
#     def seed_cabin_reservations(self):
#         """Seed cabin reservation relationships"""
#         print("🏠 Seeding cabin-reservation relationships...")
        
#         for reservation in self.reservations:
#             # Get cabins for the ship of this reservation's cruise
#             cruise_ship_cabins = [c for c in self.cabins if c.ship_id == reservation.cruise.ship_id]
            
#             if cruise_ship_cabins:
#                 # Select a random cabin that can accommodate the number of places
#                 suitable_cabins = [c for c in cruise_ship_cabins if c.num_places >= reservation.num_places]
                
#                 if suitable_cabins:
#                     selected_cabin = random.choice(suitable_cabins)
#                     cab_res = CabRes(
#                         cabin_id=selected_cabin.id,
#                         reservation_id=reservation.id,
#                         price=random.random() * 100 
#                     )
#                     self.session.add(cab_res)
        
#         self.session.flush()
#         print("   ✓ Created cabin-reservation relationships")


# def main():
#     """Main function to run the seeder"""
#     print("🚀 Initializing Cruise Management System Seeder")
#     load_dotenv(dotenv_path=".env.test")
    
#     # Initialize database manager
#     db_manager = DatabaseManager()
#     db_manager.initialize_connection(DatabaseType.POSTGRESQL)
    
#     # Create and run seeder
#     seeder = CruiseSeeder(db_manager)
#     seeder.seed_all()
    
#     print("\n🎉 Seeding process completed!")
#     print("\nSeeded data summary:")
#     print(f"   👥 Users: {len(seeder.users)}")
#     print(f"   🙋 Customers: {len(seeder.customers)}")
#     print(f"   🚢 Ships: {len(seeder.ships)}")
#     print(f"   🌍 Destinations: {len(seeder.destinations)}")
#     print(f"   📍 Places: {len(seeder.places)}")
#     print(f"   🗺️  Itineraries: {len(seeder.itineraries)}")
#     print(f"   🛳️  Cruises: {len(seeder.cruises)}")
#     print(f"   🏠 Cabins: {len(seeder.cabins)}")
#     print(f"   📝 Reservations: {len(seeder.reservations)}")


# if __name__ == "__main__":
#     main()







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
import random
from geoalchemy2.shape import from_shape
from shapely.geometry import Point

from dotenv import load_dotenv

from img_storage import  store_image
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
                self.seed_cabins()
                self.seed_cruises()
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
    

# ----------------------------------USERS-------------------------------------


    def seed_users(self):
        """Seed users table with admin, customer, and marketing users"""
        print("👥 Seeding users...")

        users_data = [
            {"email": "admin@cruise.com", "password": get_password_hash("admin123"), "type_user": "admin"},
            {"email": "marketing@cruise.com", "password": get_password_hash("marketing123"), "type_user": "marketing"},
            {"email": "john.doe@email.com", "password": get_password_hash("customer123"), "type_user": "customer"},
            {"email": "jane.smith@email.com", "password": get_password_hash("customer123"), "type_user": "customer"},
            {"email": "mike.johnson@email.com", "password": get_password_hash("customer123"), "type_user": "customer"},
            {"email": "sarah.wilson@email.com", "password": get_password_hash("customer123"), "type_user": "customer"},
            {"email": "david.brown@email.com", "password": get_password_hash("customer123"), "type_user": "customer"},
            # 15 additional users
            {"email": "linda.green@email.com", "password": get_password_hash("customer123"), "type_user": "customer"},
            {"email": "paul.white@email.com", "password": get_password_hash("customer123"), "type_user": "customer"},
            {"email": "emma.harris@email.com", "password": get_password_hash("customer123"), "type_user": "customer"},
            {"email": "oliver.martin@email.com", "password": get_password_hash("customer123"), "type_user": "customer"},
            {"email": "sophia.clark@email.com", "password": get_password_hash("customer123"), "type_user": "customer"},
            {"email": "liam.lewis@email.com", "password": get_password_hash("customer123"), "type_user": "customer"},
            {"email": "mia.robinson@email.com", "password": get_password_hash("customer123"), "type_user": "customer"},
            {"email": "noah.walker@email.com", "password": get_password_hash("customer123"), "type_user": "customer"},
            {"email": "ava.hall@email.com", "password": get_password_hash("customer123"), "type_user": "customer"},
            {"email": "logan.young@email.com", "password": get_password_hash("customer123"), "type_user": "customer"},
            {"email": "isabella.king@email.com", "password": get_password_hash("customer123"), "type_user": "customer"},
            {"email": "lucas.scott@email.com", "password": get_password_hash("customer123"), "type_user": "customer"},
            {"email": "charlotte.adams@email.com", "password": get_password_hash("customer123"), "type_user": "customer"},
        ]

        for user_data in users_data:
            user = User(**user_data)
            self.session.add(user)
            self.users.append(user)

        self.session.flush()  # Get IDs without committing
        print(f"   ✓ Created {len(self.users)} users")


# ----------------------------------CUSTOMERS-------------------------------------
    def seed_customers(self):
        """Seed customers table linked to customer users"""
        print("🙋 Seeding customers...")

        customer_users = [u for u in self.users if u.type_user == "customer"]

        customers_data = [
            {"name_customer": "John", "surname": "Doe", "date_birth": date(1985, 3, 15), "address_customer": "123 Main St, New York, NY"},
            {"name_customer": "Jane", "surname": "Smith", "date_birth": date(1990, 7, 22), "address_customer": "456 Oak Ave, Los Angeles, CA"},
            {"name_customer": "Mike", "surname": "Johnson", "date_birth": date(1988, 11, 8), "address_customer": "789 Pine Rd, Chicago, IL"},
            {"name_customer": "Sarah", "surname": "Wilson", "date_birth": date(1992, 5, 30), "address_customer": "321 Elm St, Miami, FL"},
            {"name_customer": "David", "surname": "Brown", "date_birth": date(1987, 9, 12), "address_customer": "654 Maple Dr, Seattle, WA"},
            # 15 additional customers
            {"name_customer": "Linda", "surname": "Green", "date_birth": date(1986, 4, 10), "address_customer": "111 Birch St, Austin, TX"},
            {"name_customer": "Paul", "surname": "White", "date_birth": date(1991, 6, 5), "address_customer": "222 Cedar Rd, Denver, CO"},
            {"name_customer": "Emma", "surname": "Harris", "date_birth": date(1993, 12, 17), "address_customer": "333 Spruce Ave, Boston, MA"},
            {"name_customer": "Oliver", "surname": "Martin", "date_birth": date(1989, 2, 20), "address_customer": "444 Aspen Ln, Portland, OR"},
            {"name_customer": "Sophia", "surname": "Clark", "date_birth": date(1994, 8, 25), "address_customer": "555 Willow Dr, Atlanta, GA"},
            {"name_customer": "Liam", "surname": "Lewis", "date_birth": date(1987, 1, 14), "address_customer": "666 Poplar St, Dallas, TX"},
            {"name_customer": "Mia", "surname": "Robinson", "date_birth": date(1990, 9, 3), "address_customer": "777 Chestnut Rd, San Diego, CA"},
            {"name_customer": "Noah", "surname": "Walker", "date_birth": date(1988, 11, 19), "address_customer": "888 Fir St, Phoenix, AZ"},
            {"name_customer": "Ava", "surname": "Hall", "date_birth": date(1992, 7, 7), "address_customer": "999 Redwood Ave, Houston, TX"},
            {"name_customer": "Logan", "surname": "Young", "date_birth": date(1985, 5, 23), "address_customer": "1010 Sycamore Rd, Philadelphia, PA"},
            {"name_customer": "Isabella", "surname": "King", "date_birth": date(1991, 3, 30), "address_customer": "1111 Magnolia Ln, Charlotte, NC"},
            {"name_customer": "Lucas", "surname": "Scott", "date_birth": date(1989, 10, 12), "address_customer": "1212 Dogwood St, Minneapolis, MN"},
            {"name_customer": "Charlotte", "surname": "Adams", "date_birth": date(1993, 6, 18), "address_customer": "1313 Elmwood Ave, Nashville, TN"},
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


#---------------------------------------SHIPS---------------------------------------

    def seed_ships(self):
        """Seed ships table"""
        print("🚢 Seeding ships...")

        ships_data = [
            {"gradoconf": "5", "name_ship": "Bismarck"},     # Luxury ship
            {"gradoconf": "4", "name_ship": "Santa Maria"},  # Premium ship
            {"gradoconf": "3", "name_ship": "Mayflower"},    # Standard ship
            {"gradoconf": "4", "name_ship": "Queen Mary"},   # Premium ship
            {"gradoconf": "5", "name_ship": "Titanic"},      # Luxury ship
            # 15 additional ships
            {"gradoconf": "3", "name_ship": "Endeavour"},
            {"gradoconf": "4", "name_ship": "Aurora"},
            {"gradoconf": "5", "name_ship": "Olympia"},
            {"gradoconf": "3", "name_ship": "Discovery"},
            {"gradoconf": "4", "name_ship": "Constitution"},
            {"gradoconf": "5", "name_ship": "Enterprise"},
            {"gradoconf": "3", "name_ship": "Victory"},
            {"gradoconf": "4", "name_ship": "Serenity"},
            {"gradoconf": "5", "name_ship": "Leviathan"},
            {"gradoconf": "3", "name_ship": "Horizon"},
            {"gradoconf": "4", "name_ship": "Navigator"},
            {"gradoconf": "5", "name_ship": "Majestic"},
            {"gradoconf": "3", "name_ship": "Endurance"},
            {"gradoconf": "4", "name_ship": "Calypso"},
            {"gradoconf": "5", "name_ship": "Atlantis"},
        ]

        for ship_data in ships_data:
            ship = Ship(**ship_data)
            self.session.add(ship)
            self.ships.append(ship)

        self.session.flush()
        print(f"   ✓ Created {len(self.ships)} ships")


# ---------------------------------------DESTINATIONS---------------------------------------
    def seed_destinations(self):

        """Seed destinations table"""

        print("🌍 Seeding destinations...")



        # Link delle immagini già esistenti per destinazioni originali

        image_links = {

            "Caribbean Paradise": "https://images.unsplash.com/photo-1655299417498-52f3a304c2a4?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8Mnx8Y2FyYWliaXxlbnwwfHwwfHx8MA%3D%3D&auto=format&fit=crop&q=60&w=500",

            "Mediterranean Romance": "https://images.unsplash.com/photo-1592396355679-1e2a094e8bf1?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8N3x8bWVkaXRlcnJhbmVhbnxlbnwwfHwwfHx8MA%3D%3D&auto=format&fit=crop&q=60&w=500",

            "Northern Lights Adventure": "https://images.unsplash.com/photo-1475066392170-59d55d96fe51?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8Nnx8bm9ydmVnaWF8ZW58MHx8MHx8fDA%3D&auto=format&fit=crop&q=60&w=500",

            "Tropical Hawaiian Islands": "https://images.unsplash.com/photo-1598135753163-6167c1a1ad65?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8M3x8aGF3YWlpfGVufDB8fDB8fHww&auto=format&fit=crop&q=60&w=500",

            "Alaska Wilderness": "https://images.unsplash.com/photo-1597800235425-ef23b8bcdffd?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8MTF8fGFsYXNrYXxlbnwwfHwwfHx8MA%3D%3D&auto=format&fit=crop&q=60&w=500",

            "Greek Islands Romance": "https://images.unsplash.com/photo-1601836743857-4d1e6da20a32?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8M3x8Z3JlZWslMjBpc2xhbmRzfGVufDB8fDB8fHww&auto=format&fit=crop&q=60&w=500"

        }
        # Dati delle destinazioni (originali + 15 nuove)

        destinations_data = [

            # Originali

            {"name_destination": "Caribbean Paradise", "continent": "North America", "location": (-75.0, 18.0), "type_destination": "Divertente"},

            {"name_destination": "Mediterranean Romance", "continent": "Europe", "location": (14.6029, 40.6333), "type_destination": "Romantica"},

            {"name_destination": "Northern Lights Adventure", "continent": "Europe", "location": (18.9553, 69.6492), "type_destination": "Divertente"},

            {"name_destination": "Tropical Hawaiian Islands", "continent": "Oceania", "location": (-157.8583, 21.3069), "type_destination": "Romantica"},

            {"name_destination": "Alaska Wilderness", "continent": "North America", "location": (-134.4197, 58.3019), "type_destination": "Divertente"},

            {"name_destination": "Greek Islands Romance", "continent": "Europe", "location": (25.2797, 37.4453), "type_destination": "Romantica"},

            # Nuove destinazioni

            {"name_destination": "Lisbon", "continent": "Europe", "location": (-9.1393, 38.7223), "type_destination": "Romantica"},

            {"name_destination": "Reykjavik", "continent": "Europe", "location": (-21.9426, 64.1466), "type_destination": "Divertente"},

            {"name_destination": "Sydney", "continent": "Oceania", "location": (151.2093, -33.8688), "type_destination": "Divertente"},

            {"name_destination": "Cape Town", "continent": "Africa", "location": (18.4241, -33.9249), "type_destination": "Romantica"},

            {"name_destination": "Tokyo", "continent": "Asia", "location": (139.6503, 35.6762), "type_destination": "Divertente"},

            {"name_destination": "Buenos Aires", "continent": "South America", "location": (-58.3816, -34.6037), "type_destination": "Romantica"},

            {"name_destination": "Galápagos Islands", "continent": "South America", "location": (-90.9656, -0.9538), "type_destination": "Divertente"},

            {"name_destination": "Mauritius", "continent": "Africa", "location": (57.5522, -20.3484), "type_destination": "Romantica"},

            {"name_destination": "Vancouver", "continent": "North America", "location": (-123.1207, 49.2827), "type_destination": "Divertente"},

            {"name_destination": "Dubai", "continent": "Asia", "location": (55.2708, 25.2048), "type_destination": "Romantica"},

            {"name_destination": "Singapore", "continent": "Asia", "location": (103.8198, 1.3521), "type_destination": "Divertente"},

            {"name_destination": "Auckland", "continent": "Oceania", "location": (174.7633, -36.8485), "type_destination": "Romantica"},

            {"name_destination": "Zanzibar", "continent": "Africa", "location": (39.2026, -6.1659), "type_destination": "Divertente"},

            {"name_destination": "Cartagena", "continent": "South America", "location": (-75.4794, 10.3910), "type_destination": "Romantica"},

            {"name_destination": "Hobart", "continent": "Oceania", "location": (147.3272, -42.8821), "type_destination": "Divertente"},

        ]



        for dest_data in destinations_data:

            dest_name = dest_data["name_destination"]

            lon, lat = dest_data.pop("location")

            destination = Destination(

                **dest_data,

                location=from_shape(Point(lon, lat), srid=4326)

            )

            self.session.add(destination)

            self.session.flush()

            self.destinations.append(destination)



            # Riutilizza img_url già presenti se disponibile

            remote_img_url = image_links.get(dest_name)

            if remote_img_url:
                local_path = store_image("destinations", str(destination.id), remote_img_url)
                destination.img_url = local_path



        self.session.flush()

        print(f"   ✓ Created {len(self.destinations)} destinations")



# -------------------------------PLACES-----------------------------
    def seed_places(self):
        """Seed places table linked to destinations"""
        print("📍 Seeding places...")

        # Link delle immagini già presenti o placeholder
        image_links = {
            # Originali
            "Nassau": "https://images.unsplash.com/photo-1641139404177-bd806ce296bc?ixlib=rb-4.1.0&auto=format&fit=crop&q=60&w=500",
            "Barbados": "https://images.unsplash.com/photo-1636532975297-1a2385782f4e?ixlib=rb-4.1.0&auto=format&fit=crop&q=60&w=500",
            "St. Thomas": "https://images.unsplash.com/photo-1572581811237-2657435cff78?ixlib=rb-4.1.0&auto=format&fit=crop&q=60&w=500",
            "Cozumel": "https://images.unsplash.com/photo-1579493933703-70473cdf84f8?ixlib=rb-4.1.0&auto=format&fit=crop&q=60&w=500",
            "Barcelona": "https://images.unsplash.com/photo-1583422409516-2895a77efded?ixlib=rb-4.1.0&auto=format&fit=crop&q=60&w=500",
            "Rome": "https://images.unsplash.com/photo-1529260830199-42c24126f198?ixlib=rb-4.1.0&auto=format&fit=crop&q=60&w=500",
            "Santorini": "https://images.unsplash.com/photo-1580502304784-8985b7eb7260?ixlib=rb-4.1.0&auto=format&fit=crop&q=60&w=500",
            "Monaco": "https://images.unsplash.com/photo-1631173384995-a790ddf8c532?ixlib=rb-4.1.0&auto=format&fit=crop&q=60&w=500",
            "Bergen": "https://images.unsplash.com/photo-1544085311-11a028465b03?ixlib=rb-4.1.0&auto=format&fit=crop&q=60&w=500",
            "Geiranger": "https://images.unsplash.com/photo-1598264583413-93a41bd53046?ixlib=rb-4.1.0&auto=format&fit=crop&q=60&w=500",
            "Tromsø": "https://images.unsplash.com/photo-1547987922-84cb5d854c26?ixlib=rb-4.1.0&auto=format&fit=crop&q=60&w=500",
            "Stavanger": "https://images.unsplash.com/photo-1582073389612-c18eb815b0e6?ixlib=rb-4.1.0&auto=format&fit=crop&q=60&w=500",
            # Hawaii
            "Honolulu": "https://images.unsplash.com/photo-1573992554018-83e7853bd45f?ixlib=rb-4.1.0&auto=format&fit=crop&q=60&w=500",
            "Maui": "https://images.unsplash.com/photo-1547537069-537b37a02069?ixlib=rb-4.1.0&auto=format&fit=crop&q=60&w=500",
            "Kauai": "https://images.unsplash.com/photo-1553301139-3c610dd5b1cb?ixlib=rb-4.1.0&auto=format&fit=crop&q=60&w=500",
            "Big Island": "https://images.unsplash.com/photo-1682839489584-73b933f71b88?ixlib=rb-4.1.0&auto=format&fit=crop&q=60&w=500",
            # Alaska
            "Juneau": "https://images.unsplash.com/photo-1574874066390-e885b0dabad9?ixlib=rb-4.1.0&auto=format&fit=crop&q=60&w=500",
            "Ketchikan": "https://images.unsplash.com/photo-1530888614370-0fc755ea9a68?ixlib=rb-4.1.0&auto=format&fit=crop&q=60&w=500",
            "Skagway": "https://images.unsplash.com/photo-1697137722832-e4415657ad3e?ixlib=rb-4.1.0&auto=format&fit=crop&q=60&w=500",
            "Glacier Bay": "https://images.unsplash.com/photo-1549402214-3259d82d37b9?ixlib=rb-4.1.0&auto=format&fit=crop&q=60&w=500",
            # Greek Islands
            "Mykonos": "https://images.unsplash.com/photo-1560703650-ef3e0f254ae0?ixlib=rb-4.1.0&auto=format&fit=crop&q=60&w=500",
            "Rhodes": "https://images.unsplash.com/photo-1588796503044-0a7c50edbd12?ixlib=rb-4.1.0&auto=format&fit=crop&q=60&w=500",
            "Crete": "https://images.unsplash.com/photo-1627308072164-61d3d9e3eb58?ixlib=rb-4.1.0&auto=format&fit=crop&q=60&w=500",
            "Corfu": "https://images.unsplash.com/photo-1500198894528-3819de6ad916?ixlib=rb-4.1.0&auto=format&fit=crop&q=60&w=500",
            # Placeholder per nuove destinazioni
            # "Lisbon": "https://images.unsplash.com/photo-1509460913899-2f1ef56d61a7?ixlib=rb-4.1.0&auto=format&fit=crop&q=60&w=500",
            # "Reykjavik": "https://images.unsplash.com/photo-1533640167451-0a3a1f54e21a?ixlib=rb-4.1.0&auto=format&fit=crop&q=60&w=500",
            # "Sydney": "https://images.unsplash.com/photo-1506976785307-8732c4b327a1?ixlib=rb-4.1.0&auto=format&fit=crop&q=60&w=500",
            # "Cape Town": "https://images.unsplash.com/photo-1533105079326-4f45a7f3e80c?ixlib=rb-4.1.0&auto=format&fit=crop&q=60&w=500",
            # "Tokyo": "https://images.unsplash.com/photo-1531297484001-80022131f5a1?ixlib=rb-4.1.0&auto=format&fit=crop&q=60&w=500",
            # "Buenos Aires": "https://images.unsplash.com/photo-1504711434969-e33886168f5c?ixlib=rb-4.1.0&auto=format&fit=crop&q=60&w=500",
            # "Galápagos Islands": "https://images.unsplash.com/photo-1507525428034-b723cf961d3e?ixlib=rb-4.1.0&auto=format&fit=crop&q=60&w=500",
            # "Mauritius": "https://images.unsplash.com/photo-1507525428034-b723cf961d3e?ixlib=rb-4.1.0&auto=format&fit=crop&q=60&w=500",
            # "Vancouver": "https://images.unsplash.com/photo-1493244040629-496f6d136cc3?ixlib=rb-4.1.0&auto=format&fit=crop&q=60&w=500",
            # "Dubai": "https://images.unsplash.com/photo-1521295121783-8a321d551ad2?ixlib=rb-4.1.0&auto=format&fit=crop&q=60&w=500",
            # "Singapore": "https://images.unsplash.com/photo-1562932295-65d2d32f4dc5?ixlib=rb-4.1.0&auto=format&fit=crop&q=60&w=500",
            # "Auckland": "https://images.unsplash.com/photo-1508873696983-2dfd5898f4ca?ixlib=rb-4.1.0&auto=format&fit=crop&q=60&w=500",
            # "Zanzibar": "https://images.unsplash.com/photo-1507525428034-b723cf961d3e?ixlib=rb-4.1.0&auto=format&fit=crop&q=60&w=500",
            # "Cartagena": "https://images.unsplash.com/photo-1563729784471-6c59ff02a3db?ixlib=rb-4.1.0&auto=format&fit=crop&q=60&w=500",
            # "Hobart": "https://images.unsplash.com/photo-1507525428034-b723cf961d3e?ixlib=rb-4.1.0&auto=format&fit=crop&q=60&w=500"
        }

        # Posti principali per ogni destinazione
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
            ["Mykonos", "Rhodes", "Crete", "Corfu"],
            # Nuove destinazioni
            ["Lisbon"],
            ["Reykjavik"],
            ["Sydney"],
            ["Cape Town"],
            ["Tokyo"],
            ["Buenos Aires"],
            ["Galápagos Islands"],
            ["Mauritius"],
            ["Vancouver"],
            ["Dubai"],
            ["Singapore"],
            ["Auckland"],
            ["Zanzibar"],
            ["Cartagena"],
            ["Hobart"]
        ]

        for i, place_list in enumerate(places_by_destination):
            destination = self.destinations[i]  # assume destinazioni già in ordine corrispondente
            for place_name in place_list:
                place = Place(
                    name_place=place_name,
                    destination_id=destination.id
                )
                self.session.add(place)
                self.session.flush()
                self.places.append(place)

                remote_img_url = image_links.get(place_name)
                if not remote_img_url:
                    # Se non ha un'immagine, scegline una vecchia a caso
                    remote_img_url = random.choice(list(image_links.values()))


                try:
                    local_path = store_image("places", str(place.id), remote_img_url)
                    place.img_url = local_path
                except Exception as e:
                    print(f"⚠️  Errore immagine {place_name}: {e}")
                    # fallback: assegna immagine casuale funzionante
                    fallback_url = random.choice(list(image_links.values()))

                    try:
                        local_path = store_image("places", str(place.id), fallback_url)
                        place.img_url = local_path
                    except Exception as e2:
                        print(f"🚫 Fallback fallito per {place_name}: {e2}")
                        place.img_url = None

        self.session.flush()
        print(f"   ✓ Created {len(self.places)} places")


# ---------------------------ITINERARIES---------------------------
    def seed_itineraries(self):
        """Seed itineraries table"""
        print("🗺️ Seeding itineraries...")

        itineraries_data = [
            {"name_itinerary": "7-Day Caribbean Adventure"},
            {"name_itinerary": "10-Day Mediterranean Discovery"},
            {"name_itinerary": "12-Day Northern Lights Explorer"},
            {"name_itinerary": "8-Day Hawaiian Paradise"},
            {"name_itinerary": "14-Day Alaska Expedition"},
            {"name_itinerary": "9-Day Greek Islands Romance"},
            # Nuovi itinerari
            {"name_itinerary": "Lisbon Explorer"},
            {"name_itinerary": "Reykjavik Adventure"},
            {"name_itinerary": "Sydney & New Zealand Voyage"},
            {"name_itinerary": "Cape Town Safari Cruise"},
            {"name_itinerary": "Tokyo Cultural Journey"},
            {"name_itinerary": "Buenos Aires Tango Cruise"},
            {"name_itinerary": "Galápagos Discovery"},
            {"name_itinerary": "Mauritius Tropical Cruise"},
            {"name_itinerary": "Vancouver Pacific Expedition"},
            {"name_itinerary": "Dubai Luxury Escape"},
            {"name_itinerary": "Singapore & Southeast Asia Cruise"},
            {"name_itinerary": "Auckland & Pacific Islands"},
            {"name_itinerary": "Zanzibar & Indian Ocean Cruise"},
            {"name_itinerary": "Cartagena Caribbean Cruise"},
            {"name_itinerary": "Hobart Tasmania Explorer"}
        ]

        for itinerary_data in itineraries_data:
            itinerary = Itinerary(**itinerary_data)
            self.session.add(itinerary)
            self.itineraries.append(itinerary)

        self.session.flush()
        print(f"   ✓ Created {len(self.itineraries)} itineraries")

# -----------------------------CABINS---------------------------------
    def seed_cabins(self):
        """Seed cabins table for each ship"""
        print("🏠 Seeding cabins...")
        
        cabin_types = ["singola", "doppia", "famigliare"]
        cabin_places = {"singola": 1, "doppia": 2, "famigliare": 4}
        
        for ship in self.ships:
            # Create different cabin types for each ship
            for cabin_type in cabin_types:
                # Create 3-5 cabins of each type per ship
                for _ in range(random.randint(10, 15)):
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
        self.session.flush()
        print(f"   ✓ Created {len(self.cruises)} cruises")

# ------------------------------CRUISES-------------------------------------------------------
    def seed_cruises(self):
        """Seed cruises table"""
        print("🛳️ Seeding cruises...")

        # Link immagini per crociere
        image_links = {
            "Caribbean Getaway": "https://images.unsplash.com/photo-1599640842225-85d111c60e6b?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8NHx8Y3J1aXNlfGVufDB8fDB8fHww&auto=format&fit=crop&q=60&w=500",
            "Mediterranean Odyssey": "https://images.unsplash.com/photo-1729253980009-11d209745cfa?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8MjR8fG1lZGl0ZXJyYW5lYW4lMjBjcnVpc2V8ZW58MHx8MHx8fDA%3D&auto=format&fit=crop&q=60&w=500",
            "Northern Lights Adventure": "https://images.unsplash.com/photo-1655916462555-adc309c8e919?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8NDB8fEdlaXJhbmdlcnxlbnwwfHwwfHx8MA%3D%3D&auto=format&fit=crop&q=60&w=500",
            "Hawaiian Escape": "https://images.unsplash.com/photo-1579972395339-88d24bbbd7c4?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8NDZ8fGhhd2FpaSUyMGNydWlzZXxlbnwwfHwwfHx8MA%3D%3D&auto=format&fit=crop&q=60&w=500",
            "Panama Canal Cruise": "https://images.unsplash.com/photo-1572957424485-4afac5b029a9?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8MjJ8fGFsYXNrYSUyMGNydWlzZXxlbnwwfHwwfHx8MA%3D%3D&auto=format&fit=crop&q=60&w=500",
            "Transatlantic Crossing": "https://images.unsplash.com/photo-1554254648-2d58a1bc3fd5?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8M3x8Y3J1aXNlfGVufDB8fDB8fHww&auto=format&fit=crop&q=60&w=500",
            "Lisbon Explorer": "https://images.unsplash.com/photo-1599640842225-85d111c60e6b?ixlib=rb-4.1.0&auto=format&fit=crop&q=60&w=500",
            "Reykjavik Adventure": "https://images.unsplash.com/photo-1729253980009-11d209745cfa?ixlib=rb-4.1.0&auto=format&fit=crop&q=60&w=500",
            "Sydney & New Zealand Voyage": "https://images.unsplash.com/photo-1579972395339-88d24bbbd7c4?ixlib=rb-4.1.0&auto=format&fit=crop&q=60&w=500",
            "Cape Town Safari Cruise": "https://images.unsplash.com/photo-1572957424485-4afac5b029a9?ixlib=rb-4.1.0&auto=format&fit=crop&q=60&w=500",
            "Tokyo Cultural Journey": "https://images.unsplash.com/photo-1554254648-2d58a1bc3fd5?ixlib=rb-4.1.0&auto=format&fit=crop&q=60&w=500",
            "Buenos Aires Tango Cruise": "https://images.unsplash.com/photo-1655916462555-adc309c8e919?ixlib=rb-4.1.0&auto=format&fit=crop&q=60&w=500",
            "Galápagos Discovery": "https://images.unsplash.com/photo-1599640842225-85d111c60e6b?ixlib=rb-4.1.0&auto=format&fit=crop&q=60&w=500",
            "Mauritius Tropical Cruise": "https://images.unsplash.com/photo-1729253980009-11d209745cfa?ixlib=rb-4.1.0&auto=format&fit=crop&q=60&w=500",
            "Vancouver Pacific Expedition": "https://images.unsplash.com/photo-1579972395339-88d24bbbd7c4?ixlib=rb-4.1.0&auto=format&fit=crop&q=60&w=500",
            "Dubai Luxury Escape": "https://images.unsplash.com/photo-1572957424485-4afac5b029a9?ixlib=rb-4.1.0&auto=format&fit=crop&q=60&w=500",
        }

        cruises_data = [
            # Originali
            {"name_cruise": "Caribbean Getaway", "type_cruise": self.CRUISE_TYPE_FAMILY, "ship_id": self.ships[0].id, "itinerary_id": self.itineraries[0].id, "days_start_offset": 0, "days_duration": 7},
            {"name_cruise": "Mediterranean Odyssey", "type_cruise": self.CRUISE_TYPE_TRADITIONAL_HONEYMOON, "ship_id": self.ships[1].id, "itinerary_id": self.itineraries[1].id, "days_start_offset": 10, "days_duration": 10},
            {"name_cruise": "Northern Lights Adventure", "type_cruise": self.CRUISE_TYPE_FAMILY_GENERAL, "ship_id": self.ships[2].id, "itinerary_id": self.itineraries[2].id, "days_start_offset": 25, "days_duration": 12},
            {"name_cruise": "Hawaiian Escape", "type_cruise": self.CRUISE_TYPE_ALTERNATIVE_HONEYMOON, "ship_id": self.ships[3].id, "itinerary_id": self.itineraries[3].id, "days_start_offset": 40, "days_duration": 8},
            {"name_cruise": "Panama Canal Cruise", "type_cruise": self.CRUISE_TYPE_FAMILY, "ship_id": self.ships[4].id, "itinerary_id": self.itineraries[4].id, "days_start_offset": 55, "days_duration": 14},
            {"name_cruise": "Transatlantic Crossing", "type_cruise": self.CRUISE_TYPE_TRADITIONAL_HONEYMOON, "ship_id": self.ships[0].id, "itinerary_id": self.itineraries[5].id, "days_start_offset": 75, "days_duration": 9},
            # Nuove 10 crociere
            {"name_cruise": "Lisbon Explorer", "type_cruise": self.CRUISE_TYPE_FAMILY, "ship_id": self.ships[0].id, "itinerary_id": self.itineraries[6].id, "days_start_offset": 90, "days_duration": 7},
            {"name_cruise": "Reykjavik Adventure", "type_cruise": self.CRUISE_TYPE_FAMILY_GENERAL, "ship_id": self.ships[1].id, "itinerary_id": self.itineraries[7].id, "days_start_offset": 97, "days_duration": 10},
            {"name_cruise": "Sydney & New Zealand Voyage", "type_cruise": self.CRUISE_TYPE_ALTERNATIVE_HONEYMOON, "ship_id": self.ships[2].id, "itinerary_id": self.itineraries[8].id, "days_start_offset": 107, "days_duration": 12},
            {"name_cruise": "Cape Town Safari Cruise", "type_cruise": self.CRUISE_TYPE_TRADITIONAL_HONEYMOON, "ship_id": self.ships[3].id, "itinerary_id": self.itineraries[9].id, "days_start_offset": 119, "days_duration": 9},
            {"name_cruise": "Tokyo Cultural Journey", "type_cruise": self.CRUISE_TYPE_FAMILY, "ship_id": self.ships[4].id, "itinerary_id": self.itineraries[10].id, "days_start_offset": 128, "days_duration": 8},
            {"name_cruise": "Buenos Aires Tango Cruise", "type_cruise": self.CRUISE_TYPE_ALTERNATIVE_HONEYMOON, "ship_id": self.ships[0].id, "itinerary_id": self.itineraries[11].id, "days_start_offset": 136, "days_duration": 10},
            {"name_cruise": "Galápagos Discovery", "type_cruise": self.CRUISE_TYPE_FAMILY_GENERAL, "ship_id": self.ships[1].id, "itinerary_id": self.itineraries[12].id, "days_start_offset": 146, "days_duration": 14},
            {"name_cruise": "Mauritius Tropical Cruise", "type_cruise": self.CRUISE_TYPE_FAMILY, "ship_id": self.ships[2].id, "itinerary_id": self.itineraries[13].id, "days_start_offset": 160, "days_duration": 11},
            {"name_cruise": "Vancouver Pacific Expedition", "type_cruise": self.CRUISE_TYPE_TRADITIONAL_HONEYMOON, "ship_id": self.ships[3].id, "itinerary_id": self.itineraries[14].id, "days_start_offset": 171, "days_duration": 10},
            {"name_cruise": "Dubai Luxury Escape", "type_cruise": self.CRUISE_TYPE_ALTERNATIVE_HONEYMOON, "ship_id": self.ships[4].id, "itinerary_id": self.itineraries[15].id, "days_start_offset": 181, "days_duration": 7},
        ]

        base_date = datetime.now() + timedelta(days=30)
        for cruise_data in cruises_data:
            ship = next((s for s in self.ships if s.id == cruise_data["ship_id"]), None)
            if ship is None: continue
            tot_cabins = len(ship.cabins or [])
            cruise = Cruise(
                name_cruise=cruise_data["name_cruise"],
                type_cruise=cruise_data["type_cruise"],
                ship_id=cruise_data["ship_id"],
                itinerary_id=cruise_data["itinerary_id"],
                date_start=base_date + timedelta(days=cruise_data["days_start_offset"]),
                date_end=base_date + timedelta(days=cruise_data["days_start_offset"] + cruise_data["days_duration"]),
                tot_cabins=tot_cabins
            )
            self.session.add(cruise)
            self.session.flush()
            self.cruises.append(cruise)

            # Gestione immagine
            remote_img_url = image_links.get(cruise.name_cruise)
            if remote_img_url:
                local_path = store_image("cruises", str(cruise.id), remote_img_url)
                cruise.img_url = local_path
    
# -------------------------------RESERVATIONS---------------------------------
    def seed_reservations(self):
        """Seed reservations table"""
        print("📝 Seeding reservations...")
        
        # Create 2-3 reservations per customer
        for customer in self.customers:
            num_reservations = random.randint(10, 20)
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
    
# -----------------------------ITINERARY_DESTINATIONS---------------------------------
    def seed_itinerary_destinations(self):
        """Seed itinerary-destination relationships"""
        print("🔗 Seeding itinerary-destination relationships...")

        # Mappa itinerari alle destinazioni corrispondenti per tema
        itinerary_destination_mapping = [
            # Itinerari originali
            (0, [0]),  # 7-Day Caribbean Adventure -> Caribbean Paradise
            (1, [1]),  # 10-Day Mediterranean Discovery -> Mediterranean Romance
            (2, [2]),  # 12-Day Northern Lights Explorer -> Northern Lights Adventure
            (3, [3]),  # 8-Day Hawaiian Paradise -> Tropical Hawaiian Islands
            (4, [4]),  # 14-Day Alaska Expedition -> Alaska Wilderness
            (5, [5]),  # 9-Day Greek Islands Romance -> Greek Islands Romance
            # Nuovi itinerari (associati alle nuove destinazioni)
            (6, [6]),   # Lisbon Explorer -> Lisbon
            (7, [7]),   # Reykjavik Adventure -> Reykjavik
            (8, [8]),   # Sydney & New Zealand Voyage -> Sydney
            (9, [9]),   # Cape Town Safari Cruise -> Cape Town
            (10, [10]), # Tokyo Cultural Journey -> Tokyo
            (11, [11]), # Buenos Aires Tango Cruise -> Buenos Aires
            (12, [12]), # Galápagos Discovery -> Galápagos Islands
            (13, [13]), # Mauritius Tropical Cruise -> Mauritius
            (14, [14]), # Vancouver Pacific Expedition -> Vancouver
            (15, [15]), # Dubai Luxury Escape -> Dubai
            (16, [16]), # Singapore & Southeast Asia Cruise -> Singapore
            (17, [17]), # Auckland & Pacific Islands -> Auckland
            (18, [18]), # Zanzibar & Indian Ocean Cruise -> Zanzibar
            (19, [19]), # Cartagena Caribbean Cruise -> Cartagena
            (20, [20]), # Hobart Tasmania Explorer -> Hobart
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
        print(f"   ✓ Created {len(itinerary_destination_mapping)} itinerary-destination relationships")


# -----------------------------DEPARTURE_ARRIVAL---------------------------------
    def seed_departure_arrivals(self):
        """Seed departure and arrival information"""
        print("🚢 Seeding departure/arrival information...")

        for cruise in self.cruises:
            # Ottieni le destinazioni associate all'itinerario della crociera
            cruise_destinations = [
                iti_des.destination for iti_des in cruise.itinerary.destination_associations
            ]

            if cruise_destinations:
                # Creazione partenza dalla prima destinazione
                departure_dest = cruise_destinations[0]
                dep_arr_departure = DepArr(
                    arrive=cruise.date_start,
                    departure=cruise.date_start,
                    cruise_id=cruise.id,
                    destination_id=departure_dest.id
                )
                self.session.add(dep_arr_departure)

                # Creazione arrivo all'ultima destinazione (o stessa se una sola)
                arrival_dest = cruise_destinations[-1] if len(cruise_destinations) > 1 else cruise_destinations[0]
                dep_arr_arrival = DepArr(
                    arrive=cruise.date_end,
                    departure=cruise.date_end,
                    cruise_id=cruise.id,
                    destination_id=arrival_dest.id
                )
                self.session.add(dep_arr_arrival)

        self.session.flush()
        print(f"   ✓ Created departure and arrival records for {len(self.cruises)} cruises")

# ----------------------------CABIN_RESERVATIONS---------------------------------
    def seed_cabin_reservations(self):
        """Seed cabin-reservation relationships"""
        print("🏠 Seeding cabin-reservation relationships...")

        for reservation in self.reservations:
            # Ottieni le cabine della nave della crociera associata alla prenotazione
            cruise_ship_cabins = [c for c in self.cabins if c.ship_id == reservation.cruise.ship_id]

            if cruise_ship_cabins:
                # Filtra le cabine che possono ospitare il numero di posti richiesti
                suitable_cabins = [c for c in cruise_ship_cabins if c.num_places >= reservation.num_places]

                if suitable_cabins:
                    # Seleziona una cabina casuale tra quelle adatte
                    selected_cabin = random.choice(suitable_cabins)

                    # Crea il record di associazione cabin-reservation
                    cab_res = CabRes(
                        cabin_id=selected_cabin.id,
                        reservation_id=reservation.id,
                        price=round(random.uniform(50, 500), 2)  # prezzo casuale tra 50 e 500 arrotondato a 2 decimali
                    )
                    self.session.add(cab_res)

        self.session.flush()
        print(f"   ✓ Created cabin-reservation relationships for {len(self.reservations)} reservations")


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







