# Database Seeding for Cruise Management System

This directory contains scripts for setting up and seeding the database with sample data for the cruise management system.

## Files

- `setup_db.py` - Creates all database tables
- `seeder.py` - Seeds the database with sample data
- `setup_and_seed.py` - Combined script that creates tables and seeds data

## Usage

### Prerequisites

1. Make sure your PostgreSQL database is running
2. Ensure your `.env` file is properly configured with database credentials:
   ```
   DB_USER=your_username
   DB_PASSWORD=your_password
   DB_HOST=localhost
   DB_PORT=5432
   DB_NAME=cruise_db
   ```

### Running the Seeder

#### Option 1: Complete Setup (Recommended)
Run the combined script that creates tables and seeds data:
```bash
python script/setup_and_seed.py
```

#### Option 2: Step by Step
Create tables first:
```bash
python script/setup_db.py
```

Then seed the database:
```bash
python script/seeder.py
```

## Seeded Data

The seeder creates sample data for all entities in the system:

### Users & Authentication
- **Admin User**: `admin@cruise.com` (password: `admin123`)
- **Marketing User**: `marketing@cruise.com` (password: `marketing123`)
- **Customer Users**: 5 customers with email/password combinations

### Core Entities
- **Ships**: 5 ships with different comfort levels (grades 3-5)
- **Destinations**: 6 destinations across different continents
- **Places**: 4 places per destination (24 total)
- **Itineraries**: 6 different cruise itineraries
- **Cruises**: 6 cruises with different themes and schedules
- **Cabins**: Multiple cabin types per ship (single, double, family)
- **Reservations**: Sample reservations linking customers to cruises
- **Relationships**: All junction tables are properly populated

### Data Relationships

The seeder ensures all foreign key relationships are properly maintained:

1. **Users → Customers**: Customer users are linked to customer profiles
2. **Ships → Cabins**: Each ship has multiple cabin types
3. **Destinations → Places**: Each destination has multiple places to visit
4. **Itineraries ↔ Destinations**: Many-to-many relationships via `iti_des`
5. **Cruises**: Link ships and itineraries with specific dates
6. **Reservations**: Link customers to cruises
7. **Cabin Reservations**: Link reservations to specific cabins
8. **Departure/Arrivals**: Track cruise logistics per destination

### Sample Cruise Types
- Family-friendly cruises
- Traditional honeymoon cruises
- General family cruises
- Alternative honeymoon cruises

### Sample Destinations
- Caribbean Paradise (Fun/Entertainment focused)
- Mediterranean Romance (Romantic focused)
- Northern Lights Adventure (Adventure focused)
- Tropical Hawaiian Islands (Romantic focused)
- Alaska Wilderness (Adventure focused)
- Greek Islands Romance (Romantic focused)

## Customization

To modify the seeded data:

1. Edit the data arrays in `seeder.py`
2. Adjust the `CruiseSeeder` class constants for cruise types
3. Modify the relationship mappings in the seeding methods

## Troubleshooting

### Common Issues

1. **Database Connection Errors**: Verify your `.env` file and database server
2. **Import Errors**: Ensure you're running from the project root
3. **Foreign Key Errors**: The seeder handles dependencies automatically

### Clearing Data

To reset and re-seed:
```sql
-- In your PostgreSQL database
DROP SCHEMA public CASCADE;
CREATE SCHEMA public;
```

Then re-run the setup and seeding process.

## Security Note

The seeded passwords are hashed using bcrypt. The default passwords are for development only and should not be used in production.
