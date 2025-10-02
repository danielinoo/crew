from datetime import date, datetime
import decimal
from typing import Any, List, Literal, Optional
from uuid import UUID
from dateutil import parser
from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator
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
        extra = "forbid"

#restituisce lista di utenti
class FindUserResult(BaseModel):
    founds: Optional[List[UserSchema]]
    search_options: Optional[SearchOptions]

#prende il customer dell input e lo imposta per il DB (con i dati dello user e del BaseModel) 
class CustomerDB(ModelBaseInfo):
    name_customer: str
    surname : str
    date_birth : date
    address_customer: str
    is_enabled: bool
    
#classe con tutti i dati del customer (erditati da User) con email, password, type_user
class TotalCustomerSchema(UserSchema, CustomerDB):

    class Config:
        orm_mode = True

class CustomerUpdateSchema(UserSchema):
    name_customer: Optional[str]
    surname :  Optional[str]
    date_birth :  Optional[date]
    address_customer:  Optional[str]

    class Config:
        orm_mode = True
        extra = "forbid"

#schema che prende l input dell utente
class NewCustomerSchema(BaseModel):
    name_customer: str
    surname : str
    date_birth : date
    address_customer: str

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
        extra = "forbid"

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

class BaseShipSchema(ModelBaseInfo):
    name_ship: str
    gradoconf: Literal["1", "2", "3", "4", "5"]
    is_enabled: bool
    model_config = ConfigDict(from_attributes=True)

# per get_all tabella generale index frontend
class BaseItinerarySchema(BaseModel):
    id: UUID
    name_itinerary: str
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

class DepArrInput(BaseModel):
    arrive: datetime
    departure: datetime
    destination_id: UUID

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
    cruises: List[BaseCruiseSchema]
    cabins: List[NewCabinSchema]

    class Config:
        orm_mode = True

# per get_id frontend tutte informazioni 
class AllItineraryInfo(ModelBaseInfo):
    name_itinerary : str
    cruises: List[BaseCruiseSchema]
    destinations: List[BaseDestinationSchema]

    class Config:
        orm_mode = True

class AllDestinationInfo(BaseDestinationSchema):
    places: List[PlaceBaseSchema]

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

class DestinationCreationSchema(BaseModel):
    name_destination: str
    continent: str
    type_destination: Literal["Divertente", "Romantica"]

class PlaceInputSchema(BaseModel):
    name_place: Optional[str] = None
    destination_id : Optional[UUID] = None

#UPDATE SCHEMAS

class CruiseUpdateSchema(BaseModel):
    name_cruise : Optional[str] = None
    date_start: Optional[datetime] = None
    date_end: Optional[datetime] = None
    type_cruise: Optional[Literal["Per famiglia e bambini", "Luna di miele tradizionale", "Per famiglia", "Luna di miele alternativa"]] = None
    ship_id: Optional[UUID] = None
    itinerary_id: Optional[UUID] = None
    
    class Config:
        extra = "forbid"

class CruiseResponse(ModelBaseInfo):
    name_cruise : str
    date_start:datetime
    date_end:  datetime
    type_cruise: Literal["Per famiglia e bambini", "Luna di miele tradizionale", "Per famiglia", "Luna di miele alternativa"]
    ship_id:  UUID
    itinerary_id: UUID
    is_enabled: bool

class ShipUpdateSchema(BaseModel):
    name_ship: Optional[str] = None
    gradoconf: Optional[Literal['1','2','3','4','5']]

    class Config:
        extra = "forbid"

class CruiseUpdateItinerary(BaseModel):
    id: Optional[UUID] = None
    name: Optional[str]

    class Config:
        extra = "forbid"

class DestinationUpdateItinerary(BaseModel):
    id: Optional[UUID] = None
    name : Optional[str]

    class Config:
        extra = "forbid"

class ItineraryUpdateSchema(BaseModel):
    name_itinerary: Optional[str]

    class Config:
        extra = "forbid"

class DestinationUpdateSchema(BaseModel):
    name_destination: Optional[str]
    continent: Optional[str]
    type_destination: Optional[Literal["Divertente", "Romantica"]]

    class Config:
        extra = "forbid"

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

    class Config:
        orm_mode = True

class ReservationSummarySchema(BaseModel):
    cruise_id: UUID
    customer_email: EmailStr
    customer_id: UUID
    num_places: int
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

class ReservationDetailsSchema(AllReservationInfo):
    ship: BaseShipSchema
    itinerary_id: UUID
    itinerary_name: str
    cabins: List[BaseCabinSchema]

    class Config:
        orm_mode = True

class CruiseListData(BaseCruiseSchema):
    itinerary_id: UUID
    name_itinerary: str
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
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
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

    @model_validator(mode="after")
    def check_data(cls, model):
        if model.num_cabins and model.num_guests and model.num_cabins > model.num_guests:
            raise ValueError("Number of cabins can't be greater than number of guests")
        if model.num_cabins == 0 and model.num_guests > 0:
            raise ValueError("No cabins")
        if model.date_start and model.date_end:
            if parser.parse(model.date_start) > parser.parse(model.date_end):
                raise ValueError("Start date can't be greater than end date")
        return model

class FilterInput(BaseModel):
    column_search: Optional[str] = None
    text: Optional[str] = None
    column_sort: Optional[str] = None
    order: Optional[Literal["asc", "desc"]] = None
    
    class Config:
        extra = "forbid"

class FilterUser(FilterInput):
    type_user: Optional[str] = None
    
class CabinsFiltersInput(BaseModel):
    num_guests: int
    singola: int
    doppia: int
    famigliare: int
    min_price: Optional[float] = None
    max_price: Optional[float] = None
   
    @model_validator(mode="after")
    def check_data(cls, model):
        if model.min_price and model.max_price and model.min_price > model.max_price:
            raise ValueError("Max price can't be lower than min_price")
        if (model.singola + model.doppia + model.famigliare) > model.num_guests:
            raise ValueError("Number of cabins can't be greater than number of guests")
        return model
    
class CabinDB(BaseModel):
    id: UUID
    num: str
    ship_id: UUID
    type_cabin: Literal['singola', 'doppia', 'famigliare']
    num_places: int
    price: float

class CabinsListData(BaseModel):
    lowest_price: float | None
    highest_price: float | None
    cabins: List[CabinDB]

    @model_validator(mode="after")
    def check_prices(cls, model):
        if len(model.cabins) > 0:
            if not (model.lowest_price and model.highest_price) or (model.lowest_price > model.highest_price):
                raise ValueError("Prices inconsistency")
        if len(model.cabins) == 1:
            if model.lowest_price != model.highest_price:
                raise ValueError("Prices inconsistency")
        if len(model.cabins) == 0:
            if model.lowest_price or model.highest_price:
                raise ValueError("Prices inconsistency")
        return model
    
    class Config:
        orm_mode = True
