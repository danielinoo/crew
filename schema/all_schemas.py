from datetime import date, datetime
import decimal
from typing import Any, List, Literal, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from schema.base_schema import ModelBaseInfo, SearchOptions

class BaseUser(BaseModel):
    email: EmailStr 
    password: str
    type_user: Literal["customer", "admin", "marketing"]
    class Config:
        orm_mode = True


#combina baseUser/con ModelBaseInfo per creare user completo
class UserSchema(ModelBaseInfo):
    email: EmailStr 
    password: str | None = None
    type_user: Literal["customer", "admin", "marketing"]
    class Config:
        orm_mode = True

#cerca / filtra
class FindUser(BaseModel):
    email__eq: str
    password: str
    ...

#crea / aggiorna un user
class UpdateUser(BaseModel):
    id: Optional[UUID]
    email: Optional[EmailStr]
    password: Optional[str]
    type_user: Optional[Literal["customer", "admin", "marketing"]]

    class Config:
        orm_mode = True

#restituisce lista di utenti
class FindUserResult(BaseModel):
    founds: Optional[List[UserSchema]]
    search_options: Optional[SearchOptions]

    
#classe con tutti i dati del customer (erditati da User) con email, password, type_user
class TotalCustomerSchema(UserSchema):

    name_customer: str
    surname : str
    date_birth : date
    address_customer: str
    is_enabled: bool
    

    
    class Config:
        orm_mode = True
    ...

class CustomerUpdateSchema(UserSchema):
    
    name_customer: Optional[str]
    surname :  Optional[str]
    date_birth :  Optional[date]
    address_customer:  Optional[str]

    class Config:
        orm_mode = True


#schema che prende l input dell utente
class NewCustomerSchema(BaseModel):
    name_customer: str
    surname : str
    date_birth : date
    address_customer: str


#prende il customer dell input e lo imposta per il DB (con i dati dello user e del BaseModel) 
class CustomerDB( ModelBaseInfo):
    name_customer: str
    surname : str
    date_birth : date
    address_customer: str
    is_enabled: bool
    
#per input
class NewCabinSchema(BaseModel):
    num: str
    ship_id : UUID
    type_cabin: Literal['singola', 'doppia', 'famigliare']
    num_places: int
    price: float

class UpdateCabinSchema(BaseModel):
    num: str
    ship_id : UUID
    type_cabin: Literal['singola', 'doppia', 'famigliare']
    num_places: int
    price: float
    class Config:
        orm_mode = True

class CabinAllInfo(ModelBaseInfo):
    
    num: str
    ship_id: UUID
    type_cabin: Literal['singola', 'doppia', 'famigliare']
    num_places: int
    price: Optional[float] = None
    is_enabled: bool
    class Config:
        orm_mode = True

class BaseReservationSchema(BaseModel):
    num_places : int
    cruise_id: UUID
    customer_id: UUID
    cabins: List[UUID]

class ReservationSchema(ModelBaseInfo):

    num_places : int
    cruise_id: UUID
    customer_id: UUID

class ReservationOut(ReservationSchema):
    cabin_associations : List[Any]

#PROVA PER EVITARE LOOP
class CustomerOut (ModelBaseInfo):
    reservation : List[BaseReservationSchema] = []

#BASE SCHEMAS    
        
class PlaceBaseSchema(BaseModel):

    name_place: str
    class Config:
        orm_mode = True

class PlaceDB(ModelBaseInfo):
    name_place: str
    destination_id: UUID

class BaseCruiseSchema(ModelBaseInfo):

    name_cruise: str
    date_start: datetime
    date_end: datetime
    type_cruise: Literal["Per famiglia e bambini", "Luna di miele tradizionale", "Per famiglia", "Luna di miele alternativa"]
    img_url: Optional[str]
    is_enabled: Optional[bool]
    model_config = ConfigDict(from_attributes=True)


class BaseShipSchema(BaseModel):
    id : UUID
    name_ship: str
    gradoconf: Literal["1", "2", "3", "4", "5"]
    is_enabled: bool
    model_config = ConfigDict(from_attributes=True)


# per get_all tabella generale index frontend
class BaseItinerarySchema(BaseModel):
    id: UUID
    name_itinerary: str
    created_at: datetime
    updated_at: datetime
    is_enabled: bool
    class Config:
        orm_mode = True

class BaseDestinationSchema(ModelBaseInfo):

    name_destination: str
    continent: str
    type_destination: Literal["Divertente", "Romantica"]
    is_enabled: Optional[bool] = None
    class Config:
            orm_mode = True

class BaseCabinSchema(ModelBaseInfo):
    num: str
    type_cabin: Literal['singola', 'doppia', 'famigliare']

    class Config:
            orm_mode = True

class DepArrSchema(ModelBaseInfo):

    arrive: datetime
    departure: datetime
    destination: BaseDestinationSchema

    class Config:
        orm_mode = True

#ALLINFO SCHEMAS

class AllCruiseInfo(BaseCruiseSchema):
    
    ship: BaseShipSchema 
    itinerary_id: UUID
    itinerary_name: str
    destination_associations: List[DepArrSchema]

    class Config:
        orm_mode = True

class AllShipInfo(BaseShipSchema):
    
    id: UUID
    cruises: List[BaseCruiseSchema]
    cabins: List[NewCabinSchema]
    
    class Config:
        orm_mode = True

# per get_id frontend tutte informazioni 
class AllItineraryInfo(BaseModel):

    id: UUID
    name_itinerary : str
    cruises: List[BaseCruiseSchema]
    destinations: List[BaseDestinationSchema]
    is_enabled: bool
    
    
    class Config:
        orm_mode = True


class AllDestinationInfo(BaseModel):

    id: UUID
    places: List[PlaceBaseSchema]
    name_destination: str
    continent: str
    type_destination: Literal["Divertente", "Romantica"]

    class Config:
        orm_mode = True

class AllReservationInfo(BaseModel):

    id: UUID
    cruise: BaseCruiseSchema
    price: decimal.Decimal
    status: str
    
    class Config:
        orm_mode = True    

#CREATION SCHEMAS

class CruiseCreationSchema(BaseModel):
    
    ship_id: UUID
    itinerary_id: UUID
    name_cruise: str
    date_start: datetime
    date_end:  datetime
    type_cruise:Literal['Per famiglia e bambini', 'Luna di miele tradizionale', 'Per famiglia', 'Luna di miele alternativa']     

class ShipCreationSchema(BaseModel):
    name_ship: str
    gradoconf: Literal["1", "2", "3", "4", "5"]


    class Config:
        orm_mode = True

class ItineraryCreationSchema(BaseItinerarySchema):

    class Config:
        orm_mode = True


class DestinationCreationSchema(BaseModel):

    name_destination: str
    continent: str
    type_destination: Literal["Divertente", "Romantica"]

class PlaceCreationSchema(PlaceBaseSchema):

    destination_id : UUID



#UPDATE SCHEMAS

class CruiseUpdateSchema(BaseModel):
    # id: Optional[UUID] = None
    # created_at: datetime = Field(default_factory=datetime.now)
    # updated_at: datetime = Field(default_factory=datetime.now)
    
    name_cruise : Optional[str] = None
    date_start: Optional[datetime] = None
    date_end: Optional[datetime] = None
    type_cruise: Optional[Literal["Per famiglia e bambini", "Luna di miele tradizionale", "Per famiglia", "Luna di miele alternativa"]] = None
    ship_id: Optional[UUID] = None
    itinerary_id: Optional[UUID] = None

class CruiseResponse(ModelBaseInfo):
    # id: UUID
    # created_at: datetime = Field(default_factory=datetime.now)
    # updated_at: datetime = Field(default_factory=datetime.now)
    
    name_cruise : str
    date_start:datetime
    date_end:  datetime
    type_cruise: Literal["Per famiglia e bambini", "Luna di miele tradizionale", "Per famiglia", "Luna di miele alternativa"]
    ship_id:  UUID
    itinerary_id: UUID
    is_enabled: bool



# class ShipUpdateSchema(BaseShipSchema):


class ShipUpdateSchema(BaseModel):
    name_ship: Optional[str] = None
    gradoconf: Optional[Literal['1','2','3','4','5']]


class CruiseUpdateItinerary(BaseModel):
    id: Optional[UUID] = None
    name: Optional[str]
class DestinationUpdateItinerary(BaseModel):
    id: Optional[UUID] = None
    name : Optional[str]

class ItineraryUpdateSchema(BaseModel):
    

    # id: Optional[UUID] = None
    name_itinerary: Optional[str]

    
class DestinationUpdateSchema(BaseModel):
    
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    name_destination: Optional[str]
    continent: Optional[str]
    type_destination: Optional[Literal["Divertente", "Romantica"]]




class AddDestToItinerary(BaseItinerarySchema):

    destination_id: UUID

#frontend schema

#lista di destination per create Itinerary
class destinationItinerary(BaseModel):
    id: UUID

class newItinerany (BaseModel):
    name_itinerary: str

class ListCabinShip(BaseModel):
    ship_id: UUID
    ship_name: str
    cabins: List[CabinAllInfo]
    class Config:
        orm_mode = True



class placeBase(BaseModel):
    place_id: UUID
    place_name : str
    is_enabled : bool

class DestinationListPlaces(BaseModel):
    # destination_id : UUID
    places: list[placeBase]

class StatData(BaseModel):
    count_reservations : int
    count_cruise : int
    count_destination : int
    class Config:
        orm_mode = True

class ReservationSummarySchema(BaseModel):
    cruise_id: UUID
    customer_id: UUID
    customer_email: EmailStr
    num_place: int
    cruise_name: str

class CountUser(BaseModel):
    count: int
    count_active: int
    count_inactive: int
    admin_total: int
    admin_active: int
    admin_inactive: int
    marketing_total: int
    marketing_active: int
    marketing_inactive: int
    customer_total: int
    customer_active: int
    customer_inactive: int

class CruiseSummary(BaseModel):
    cruise_name: str
    ship_name: str
    itinerary_name: str
    continent : str

class ItineraryReservations(BaseModel):
    itinerary_name: str
    count_reservations : int

class SummaryItinerary(BaseModel):
    id: UUID
    name_itinerary: str
    count_cruise : int
    count_destination : int
    is_enabled: bool

    class Config:
        orm_mode = True

class ReservationDetailsSchema(AllReservationInfo):

    ship: BaseShipSchema
    itinerary_id: UUID
    itinerary_name: str
    cabins: List[BaseCabinSchema]

    class Config:
        orm_mode = True

class CruiseListData(BaseCruiseSchema):
    itinerary_id: UUID
    itinerary_name: str
    ship: BaseShipSchema
    lowest_price: Optional[float] = None
    highest_price: Optional[float] = None


    model_config = ConfigDict(from_attributes=True)

class UserInfo(BaseModel):
    id: UUID
    email: EmailStr 
    password: str
    type_user: Literal["customer", "admin", "marketing"]
    is_enabled: bool

# per chiamata post filtro user per tipo
class TypeUserFilter(BaseModel):
    type_user: str


class UserDetails(BaseModel):
    id: UUID
    email: EmailStr 
    type_user: Literal["customer", "admin", "marketing"]
    is_enabled: bool
    created_at : datetime = Field(default_factory=datetime.now)
    updated_at  : datetime = Field(default_factory=datetime.now)
    is_enabled: bool

class CustomerReservationInfo(BaseModel):
    customer_id: UUID
    name_customer: str
    reservation_id: UUID
    name_cruise: str
    cruise_id: UUID
    cabins: List[CabinAllInfo]
    cancelled: bool
    cancelled_at: Optional[datetime] = None
    price: decimal.Decimal
    class Config:
        orm_mode = True

class CruiseFiltersInput(BaseModel):
    num_guests: int
    num_cabins: int
    name_itinerary: Optional[str]
    date_start: Optional[str]
    date_end: Optional[str]
    cruise_type: Optional[List[Literal["Per famiglia e bambini", "Luna di miele tradizionale", "Per famiglia", "Luna di miele alternativa"]]]
    gradoconf: Optional[List[Literal["1", "2", "3", "4", "5"]]]

class FilterInput(BaseModel):
    column_search: Optional[str] = None
    text: Optional[str] = None
    column_sort: Optional[str] = None
    order: Optional[Literal["asc", "desc"]] = None

# per filtri homepage frontend
class SearchDestinations(BaseModel):
    continent: Optional[str] = None
    type: Optional[Literal["Divertente", "Romantica"]] = None
    class Config:
        orm_mode = True

class FilterUser(FilterInput):
    type_user: Optional[str] = None
class CabinsFiltersInput(BaseModel):
    num_guests: int
    singola: int
    doppia: int
    famigliare: int
    min_price: Optional[float]
    max_price: Optional[float]
   
class CabinDB(BaseModel):
    id: UUID
    num: str
    ship_id: UUID
    type_cabin: Literal['singola', 'doppia', 'famigliare']
    num_places: int
    price: float


class CabinsListData(BaseModel):
    lowest_price: float
    highest_price: float
    cabins: List[CabinDB]

    class Config:
        orm_mode = True
