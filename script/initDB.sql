
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "postgis";   --estenzione per coordinate


CREATE TYPE tipoCab as ENUM('singola','doppia','famigliare');

CREATE TYPE tipocrociera as ENUM('Per famiglia e bambini' ,'Luna di miele tradizionale','Per famiglia','Luna di miele alternativa');

CREATE TYPE voto as ENUM('1','2','3','4','5');

CREATE TYPE tipCli as ENUM('customer','admin','marketing');

CREATE TYPE tipoDest AS ENUM('Divertente','Romantica');



create table if not exists ships (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name_ship VARCHAR(255) NOT NULL,
    gradoconf voto DEFAULT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW(),
    is_enabled boolean NOT NULL DEFAULT true
);

create table if not exists itineraries (

    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name_itinerary VARCHAR(100) NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW(),
    is_enabled boolean NOT NULL DEFAULT true

);

create table if not exists  cruises(

    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name_cruise VARCHAR(100) NOT NULL,
    date_start TIMESTAMP NOT NULL,
    date_end TIMESTAMP NOT NULL,
    ship_id UUID NOT NULL,
    itinerary_id UUID NOT NULL,
    type_cruise tipocrociera NOT NULL,
    img_url VARCHAR,
    tot_cabins INT NOT NULL DEFAULT 0,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW(),
    is_enabled boolean NOT NULL DEFAULT true,

    FOREIGN KEY (ship_id) REFERENCES ships(id)  
        ON DELETE CASCADE  
        ON UPDATE CASCADE
        DEFERRABLE, 

    FOREIGN KEY (itinerary_id) REFERENCES itineraries(id)  
        ON DELETE CASCADE  
        ON UPDATE CASCADE
        DEFERRABLE
);



create table if not exists  users(

        id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
        email VARCHAR(100) NOT NULL UNIQUE,
        password VARCHAR(100) NOT NULL,
        type_user tipCli,
        created_at TIMESTAMP NOT NULL DEFAULT NOW(),
        updated_at TIMESTAMP NOT NULL DEFAULT NOW(),
        is_enabled boolean NOT NULL DEFAULT true

     );

    
create table if not exists  customers(

        id UUID PRIMARY KEY NOT NULL,
        name_customer VARCHAR(100) NOT NULL,
        surname VARCHAR(100) NOT NULL,
        date_birth DATE NOT NULL,
        address_customer VARCHAR(100) NOT NULL,
        created_at TIMESTAMP NOT NULL DEFAULT NOW(),
        updated_at TIMESTAMP NOT NULL DEFAULT NOW(),
        is_enabled boolean NOT NULL DEFAULT true,

    FOREIGN KEY (id) REFERENCES users(id)  
        ON DELETE CASCADE
        ON UPDATE CASCADE
        DEFERRABLE

     );
    


create table if not exists cabins (

    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    num VARCHAR(5) NOT NULL,
    type_cabin tipoCab,
    ship_id UUID NOT NULL,
    num_places INT  NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW(),
    is_enabled boolean NOT NULL DEFAULT true,
    price decimal NOT NULL,

    FOREIGN KEY (ship_id) REFERENCES ships(id)   
        ON DELETE CASCADE  
        ON UPDATE CASCADE
        DEFERRABLE,

    UNIQUE (ship_id, num) 

);



create table if not exists reservations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    num_places INT NOT NULL,
    customer_id  UUID NOT NULL,
    cruise_id  UUID NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW(),
    is_enabled boolean NOT NULL DEFAULT true,
    cancelled boolean DEFAULT false,
    cancelled_at TIMESTAMP DEFAULT NULL,

    FOREIGN KEY (customer_id) REFERENCES customers(id)  
        
        ON DELETE CASCADE      
        ON UPDATE CASCADE
        DEFERRABLE,

    FOREIGN KEY (cruise_id) REFERENCES cruises(id)  
        ON DELETE CASCADE      
        ON UPDATE CASCADE
        DEFERRABLE
    
);


create table if not exists cab_res(

    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    cabin_id UUID NOT NULL,
    reservation_id UUID NOT NULL,
    price decimal NOT NULL,
    is_enabled boolean NOT NULL DEFAULT true,

    FOREIGN KEY (cabin_id) REFERENCES cabins(id)  
        ON DELETE CASCADE      
        ON UPDATE CASCADE
        DEFERRABLE ,

    FOREIGN KEY (reservation_id) REFERENCES reservations(id)  
        ON DELETE CASCADE      
        ON UPDATE CASCADE
        DEFERRABLE 
);



create table if not exists destinations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name_destination VARCHAR(100) NOT NULL,
    continent VARCHAR(100) NOT NULL,
    location GEOGRAPHY(Point, 4326) ,  -- SRID 4326 corrisponde al WGS 84 (World Geodetic System 1984) — è lo standard GPS mondiale 
    type_destination tipoDest NOT NULL,
    img_url VARCHAR,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW(),
    is_enabled boolean NOT NULL DEFAULT true

);

--esempio inserimento destinatione + coordinate
-- INSERT INTO destinations (name_destination, continent, location, type_destination)
-- VALUES (
--     'Barcellona',
--     'Europa',
--     ST_SetSRID(ST_MakePoint(2.1734, 41.3851), 4326),  --> l' ordine di point è LONGITUDINE, LATITUDINE
--     'Divertente'
-- );

create table if not exists iti_des(

    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    itinerary_id UUID NOT NULL,
    destination_id UUID NOT NULL,
    is_enabled boolean NOT NULL DEFAULT true,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW(),

    FOREIGN KEY (itinerary_id) REFERENCES itineraries(id)  
        ON DELETE CASCADE      
        ON UPDATE CASCADE
        DEFERRABLE ,

    FOREIGN KEY (destination_id) REFERENCES destinations(id)  
        ON DELETE CASCADE      
        ON UPDATE CASCADE
        DEFERRABLE 
);




create table if not exists dep_arr(

    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    cruise_id UUID NOT NULL,
    destination_id UUID NOT NULL,
    arrive TIMESTAMP NOT NULL,
    departure TIMESTAMP NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW(),
    is_enabled boolean NOT NULL DEFAULT true,

    FOREIGN KEY (cruise_id) REFERENCES cruises(id)  
        ON DELETE CASCADE      
        ON UPDATE CASCADE
        DEFERRABLE ,

    FOREIGN KEY (destination_id) REFERENCES destinations(id)  
        ON DELETE CASCADE      
        ON UPDATE CASCADE
        DEFERRABLE 
);



create table if not exists  places(

    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name_place VARCHAR(100),
    destination_id  UUID NOT NULL,
    img_url VARCHAR,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW(),
    is_enabled boolean NOT NULL DEFAULT true,

    FOREIGN KEY (destination_id) REFERENCES destinations(id) 
        ON DELETE CASCADE      
        ON UPDATE CASCADE
        DEFERRABLE 
);

INSERT INTO users (email, password, type_user)
VALUES ('admin@example.com', '$2b$12$PXMvI3p5QPN/TvBef5HQXew3QBIX1MBKJiGcGynuyJrY/pYid84tq', 'admin');
-- LA PASSWORD È '12345678'
