
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";


CREATE TYPE tipoCab as ENUM('singola','doppia','famigliare');

CREATE TYPE tipocrociera as ENUM('Per famiglia e bambini' ,'Luna di miele tradizionale','Per famiglia','Luna di miele alternativa');

CREATE TYPE voto as ENUM('1','2','3','4','5');

CREATE TYPE tipCli as ENUM('Cliente','Gestore','Ufficio marketing');

CREATE TYPE tipoDest AS ENUM('Divertente','Romantica');



create table if not exists ships (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    gradoConf voto DEFAULT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW()

);


create table if not exists  cruises(

    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    date_start TIMESTAMP NOT NULL,
    date_end TIMESTAMP NOT NULL,
    ship UUID NOT NULL,
    type_cruise tipocrociera NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW(),


    FOREIGN KEY (ship) REFERENCES ships(id)  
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
        updated_at TIMESTAMP NOT NULL DEFAULT NOW()
     );

    
create table if not exists  customers(

        id UUID PRIMARY KEY NOT NULL,
        name_costumer VARCHAR(100) NOT NULL,
        surname VARCHAR(100) NOT NULL,
        date_birth DATE NOT NULL,
        address_costumer VARCHAR(100) NOT NULL,
        created_at TIMESTAMP NOT NULL DEFAULT NOW(),
        updated_at TIMESTAMP NOT NULL DEFAULT NOW(),

        FOREIGN KEY (id) REFERENCES users(id)  
                    ON DELETE CASCADE
                    ON UPDATE CASCADE
                    DEFERRABLE

     );
    


create table if not exists cabins (

    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    type_cabin tipoCab,
    ship UUID NOT NULL,
    num_places INT  NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW(),

    FOREIGN KEY (ship) REFERENCES ships(id)   
        ON DELETE CASCADE  
        ON UPDATE CASCADE
           DEFERRABLE 

);



create table if not exists reservations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    istante TIMESTAMP,
    num_places INT NOT NULL,
    customer  UUID NOT NULL,
    cruise  UUID NOT NULL,
    cabin  UUID NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW(),

             FOREIGN KEY (customer) REFERENCES customers(id)  
                    
                    ON DELETE CASCADE      
                     ON UPDATE CASCADE
                        DEFERRABLE,

         FOREIGN KEY (cruise) REFERENCES cruises(id)  
                    ON DELETE CASCADE      
                     ON UPDATE CASCADE
                        DEFERRABLE,

         FOREIGN KEY (cabin) REFERENCES cabins(id)  
                    ON DELETE CASCADE      
                     ON UPDATE CASCADE
                    DEFERRABLE 


    
);



create table if not exists itinerary (

    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name_itinerary VARCHAR(100) NOT NULL,
    cruise  UUID NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW(),
    FOREIGN KEY (cruise) REFERENCES cruises(id)  
    
        ON DELETE CASCADE      
        ON UPDATE CASCADE
        DEFERRABLE 
);


create table if not exists destinations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name_destination VARCHAR(100) NOT NULL,
    continent VARCHAR(100) NOT NULL,
    type_destination tipoDest NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW()

);


create table if not exists dep_arr(

    cruise_id UUID NOT NULL,
    destination_id UUID NOT NULL,
    arrive TIMESTAMP NOT NULL,
    departure TIMESTAMP NOT NULL,
    PRIMARY KEY (cruise_id,destination_id),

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
    destination  UUID NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW(),



    FOREIGN KEY (destination) REFERENCES destinations(id) 

        ON DELETE CASCADE      
        ON UPDATE CASCADE
         DEFERRABLE 



);

INSERT INTO users (email, password, type_user)
VALUES ('gestore@example.com', '$2b$12$PXMvI3p5QPN/TvBef5HQXew3QBIX1MBKJiGcGynuyJrY/pYid84tq', 'Gestore');
-- LA PASSWORD È '12345678'
