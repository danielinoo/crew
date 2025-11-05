from datetime import date, datetime
import decimal
from typing import List, Literal, Optional
from uuid import UUID
from dateutil import parser
from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_serializer, model_validator
from schema.base_schema import ModelBaseInfo
from schema.custom_types import NonEmptyStr

class BaseUser(BaseModel):
    email: EmailStr 
    password: NonEmptyStr
    type_user: Literal["customer", "admin", "marketing"]

class PutUser(BaseModel):
    email: EmailStr 
    type_user: Literal["customer", "admin", "marketing"]

class UserSchema(BaseModel):
    id: UUID
    email: EmailStr 
    type_user: Literal["customer", "admin", "marketing"]

    class Config:
        orm_mode = True

class CustomerDB(BaseModel):
    id: UUID
    name_customer: str
    surname: str
    date_birth: date
    address_customer: str
    
class CabinAllInfo(BaseModel):
    id: UUID
    num: str
    ship_id: UUID
    type_cabin: Literal['singola', 'doppia', 'famigliare']
    num_places: int
    price: Optional[float] = None
    is_enabled: bool

    class Config:
        orm_mode = True

class CustomerReservationInfo(BaseModel):
    reservation_id: UUID
    name_cruise: str
    cabins: List[CabinAllInfo]
    cancelled: bool
    cancelled_at: Optional[datetime] = None
    price: decimal.Decimal
    
    class Config:
        orm_mode = True

class TotalCustomerSchema(UserSchema, CustomerDB):
    is_enabled: bool
    created_at: datetime
    updated_at: datetime
    reservations: List[CustomerReservationInfo]
    class Config:
        orm_mode = True

class LoggedCustomerDetails(CustomerDB):
    email: EmailStr
    created_at: datetime
    updated_at: datetime
    reservations: int

    class Config:
        orm_mode = True

class NewCustomerSchema(BaseModel):
    name_customer: NonEmptyStr
    surname: NonEmptyStr
    date_birth: NonEmptyStr | date
    address_customer: NonEmptyStr

class NewCabinSchema(BaseModel):
    num: NonEmptyStr
    ship_id: UUID
    type_cabin: Literal['singola', 'doppia', 'famigliare']
    num_places: int
    price: float

class BaseReservationSchema(BaseModel):
    num_places: int
    cruise_id: UUID
    cabins: List[UUID]

    @model_validator(mode="after")
    def validate_fields(self):
        if self.num_places <= 0:
            raise ValueError("Guests can't be 0")
        if len(self.cabins) <= 0:
            raise ValueError("Cabins can't be 0")
        if not (self.num_places >= len(self.cabins)):
            raise ValueError("You need at least one guest per cabin")
        return self

class ReservationSchema(ModelBaseInfo):
    num_places: int
    cruise_id: UUID
    customer_id: UUID

class PlaceBaseSchema(BaseModel):
    name_place: str
    img_url: Optional[str] = None

    class Config:
        orm_mode = True

class BaseCruiseSchema(BaseModel):
    id: UUID
    name_cruise: str
    date_start: datetime
    date_end: datetime
    type_cruise: Literal["Per famiglia e bambini", "Luna di miele tradizionale", "Per famiglia", "Luna di miele alternativa"]
    img_url: Optional[str]
    is_enabled: Optional[bool]
    
    model_config = ConfigDict(from_attributes=True)

class BaseShipSchema(BaseModel):
    id: UUID
    name_ship: str
    gradoconf: Literal["1", "2", "3", "4", "5"]
    is_enabled: bool

    model_config = ConfigDict(from_attributes=True)

class ShipLimitInfo(BaseModel):
    id: UUID
    name_ship: str

    class Config:
        orm_mode = True

class BaseDestinationSchema(BaseModel):
    id: UUID
    name_destination: str
    continent: str
    type_destination: Literal["Divertente", "Romantica"]
    is_enabled: Optional[bool] = None
    img_url : Optional[str] = None

    class Config:
        orm_mode = True

class BaseCabinSchema(BaseModel):
    id: UUID
    num: str
    type_cabin: Literal['singola', 'doppia', 'famigliare']

    class Config:
        orm_mode = True

class DepArrInput(BaseModel):
    arrive: datetime
    departure: datetime
    destination_id: UUID

class DepArrDelete(BaseModel):
    deparr_id: UUID
    model_config = {
        "from_attributes": True
    }

class DepArrOutput(DepArrInput):
    id: UUID
    name_destination: str
    model_config = {
        "from_attributes": True  
    }


class DepArrSchema(BaseModel):
    id: UUID
    arrive: datetime
    departure: datetime
    destination: BaseDestinationSchema

    class Config:
        orm_mode = True

class AllCruiseInfo(BaseCruiseSchema):
    created_at: datetime
    updated_at: datetime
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

class AllItineraryInfo(ModelBaseInfo):
    name_itinerary : str
    is_enabled: Optional[bool] = None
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

class CruiseCreationSchema(BaseModel):
    ship_id: UUID
    itinerary_id: UUID
    name_cruise: NonEmptyStr
    date_start: datetime
    date_end:  datetime
    type_cruise:Literal['Per famiglia e bambini', 'Luna di miele tradizionale', 'Per famiglia', 'Luna di miele alternativa']     

class ShipCreationSchema(BaseModel):
    name_ship: NonEmptyStr
    gradoconf: Literal["1", "2", "3", "4", "5"]

    class Config:
        orm_mode = True

class DestinationCreationSchema(BaseModel):
    name_destination: NonEmptyStr
    continent: NonEmptyStr
    longitude: float
    latitude: float
    type_destination: Literal["Divertente", "Romantica"]

class PlaceUpdateSchema(BaseModel):
    name_place: Optional[NonEmptyStr] = None

class PlaceCreationSchema(BaseModel):
    name_place: NonEmptyStr
    destination_id: UUID

class CruiseUpdateSchema(BaseModel):
    name_cruise : Optional[NonEmptyStr] = None
    date_start: Optional[datetime] = None
    date_end: Optional[datetime] = None
    type_cruise: Optional[Literal["Per famiglia e bambini", "Luna di miele tradizionale", "Per famiglia", "Luna di miele alternativa"]] = None
    ship_id: Optional[UUID] = None
    itinerary_id: Optional[UUID] = None
    
    class Config:
        extra = "forbid"

class CruiseResponse(ModelBaseInfo):
    name_cruise: str
    date_start: datetime
    date_end: datetime
    type_cruise: Literal["Per famiglia e bambini", "Luna di miele tradizionale", "Per famiglia", "Luna di miele alternativa"]
    ship_id: UUID
    itinerary_id: UUID
    is_enabled: bool

class ShipUpdateSchema(BaseModel):
    name_ship: Optional[NonEmptyStr] = None
    gradoconf: Optional[Literal['1','2','3','4','5']]

    class Config:
        extra = "forbid"

class ItineraryUpdateSchema(BaseModel):
    name_itinerary: Optional[NonEmptyStr]

    class Config:
        extra = "forbid"

class DestinationUpdateSchema(BaseModel):
    name_destination: Optional[NonEmptyStr]
    continent: Optional[NonEmptyStr]
    img_url : Optional[str] = None
    type_destination: Optional[Literal["Divertente", "Romantica"]]

    class Config:
        extra = "forbid"

class newItinerany (BaseModel):
    name_itinerary: NonEmptyStr

class ListCabinShip(BaseModel):
    ship_id: UUID
    ship_name: str
    cabins: List[CabinAllInfo]

    class Config:
        orm_mode = True

class DestinationLimitInfo(BaseModel):
    id : UUID
    name_destination : str
    is_enabled : bool
    class Config:
        orm_mode = True

class ItineraryLimitInfo(BaseModel):
    name_itinerary: str
    id: UUID

    class Config:
        orm_mode = True

class BaseItinerarySchema(ModelBaseInfo):
    name_itinerary: str
    is_enabled: bool
    destinations: Optional[List[DestinationLimitInfo]] = None

    class Config:
        orm_mode = True

class placeBase(BaseModel):
    id: UUID
    name_place : str
    is_enabled : bool
    img_url : Optional[str] = None

    class Config:
        orm_mode = True

class placeList(BaseModel):
    id: UUID
    name_place: str
    is_enabled: bool
    img_url: Optional[str] = None
    destination_id: UUID
    
    class Config:
        orm_mode = True

class DestinationDetails(BaseDestinationSchema):
    itineraries: List[BaseItinerarySchema]
    places: List[placeBase]

    class Config:
        orm_mode = True

class StatData(BaseModel):
    count_reservations : int
    count_cruise : int
    count_destination : int
    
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







# roba per stats reservations marketing
class ItineraryReservations(BaseModel):
    itinerary_name: str
    itinerary_id: Optional[UUID] = None
    count_reservations : int

    class Config:
        orm_mode = True





# itinerario
class LimitCruiseInfo(BaseModel):
    name_cruise : str
    cruise_id : UUID
    date: datetime
    count_reservations : int
    class Config:
        orm_mode = True

class destinationReservations(BaseModel):
    type_destination : str
    count_reservations : int
    class Config:
        orm_mode = True





class ReservationStats(BaseModel):
    cruises : List[LimitCruiseInfo]
    # tot_res_cruise: int = Field(default=0)

    itineraries : List[ItineraryReservations]
    # tot_res_iti: int = Field(default=0)

    destinations:  List[destinationReservations]

    tot_res_div: int = Field(default=0)
    tot_res_rom: int = Field(default=0)
    tot_res_month: dict[str, int] = Field(default_factory=dict)

    tot_res: int = Field(default=0)
    

    class Config:
        orm_mode = True
    
    @field_serializer("tot_res_month")
    def compute_tot_per_month(self, value, info):
        res = {}
        for cruise in self.cruises:
            month = cruise.date.strftime("%m")  
            res[month] = res.get(month, 0) + cruise.count_reservations
        return res


    @field_serializer("tot_res_div")
    def compute_tot_div(self, value, info):
        return sum(it.count_reservations for it in self.destinations if it.type_destination == "Divertente")
    
    @field_serializer("tot_res_rom")
    def compute_tot_rom(self, value, info):
        return sum(it.count_reservations for it in self.destinations if it.type_destination == "Romantica")


    @field_serializer("tot_res")
    def compute_tot_res(self, value, info):
        return sum(it.count_reservations for it in self.cruises)




# per get all reservation marketing
class ReservationMarketingList(BaseModel):
    customer_email: EmailStr
    reservation_id: UUID
    name_cruise: str
    cabins: List[str]
    cancelled: bool
    price: decimal.Decimal
    
    class Config:
        orm_mode = True

class CabinLimitInfo(BaseModel):
    id : UUID
    num: str
    available : bool
    type_cabin : str

    class Config:
        orm_mode = True
        

# singola CROCIERA
class CabinReservations(BaseModel):
    name_cruise : str
    cruise_id : UUID
    cabins : List[CabinLimitInfo]
    tot_cabins : int = Field(default=0)
    booked_cabins : int = Field(default=0)
    available_cabins : int = Field(default=0)
    

    class Config:
        orm_mode = True


    @field_serializer("tot_cabins")
    def compute_tot_cabins(self, value, info):
        return len(self.cabins)
    
    @field_serializer("booked_cabins")
    def compute_booked_cabins(self, value, info):
        return len([c for c in self.cabins if c.available == False])
    
    @field_serializer("available_cabins")
    def compute_available_cabins(self, value, info):
        return len([c for c in self.cabins if c.available == True])
    
    

class ReservationsChart(BaseModel):
    continent: str
    itineraries: List[ItineraryReservations | None]
    tot_res: int = Field(default=0)

    class Config:
        orm_mode = True

    @field_serializer("tot_res")
    def compute_tot_res(self, value, info):
        return sum(it.count_reservations for it in self.itineraries)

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
    name_itinerary: str
    ship: BaseShipSchema
    lowest_price: Optional[float] | None
    highest_price: Optional[float] | None
    
    model_config = ConfigDict(from_attributes=True)

class UserInfo(BaseModel):
    id: UUID
    email: EmailStr 
    type_user: Literal["customer", "admin", "marketing"]
    is_enabled: bool

    class Config:
        orm_mode = True

class UserDetails(ModelBaseInfo):
    email: EmailStr 
    type_user: Literal["customer", "admin", "marketing"]
    is_enabled: bool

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
    def check_data(self):
        if self.num_cabins and self.num_guests and self.num_cabins > self.num_guests:
            raise ValueError("Number of cabins can't be greater than number of guests")
        if self.num_cabins == 0 and self.num_guests > 0:
            raise ValueError("No cabins")
        if self.date_start and self.date_end:
            if parser.parse(self.date_start) > parser.parse(self.date_end):
                raise ValueError("Start date can't be greater than end date")
        return self

class DestinationMapData(BaseModel):
    id: UUID
    name: str
    latitude: float
    longitude: float
    is_enabled: bool
    img_url : Optional[str]
    itineraries: List[ItineraryLimitInfo]

    class Config:
        orm_mode = True

class FilterInput(BaseModel):
    column_search: Optional[str] = None
    text: Optional[str] = None
    column_sort: Optional[str] = None
    order: Optional[Literal["asc", "desc"]] = None
    
    class Config:
        extra = "forbid"

# per filtri homepage frontend
class SearchDestinations(BaseModel):
    continent: Optional[str] = None
    type_destination: Optional[Literal["Divertente", "Romantica"]] = None
    class Config:
        orm_mode = True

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
    def check_data(self):
        if self.min_price and self.max_price and self.min_price > self.max_price:
            raise ValueError("Max price can't be lower than min_price")
        if (self.singola + self.doppia + self.famigliare) > self.num_guests:
            raise ValueError("Number of cabins can't be greater than number of guests")
        return self
    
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
    def check_prices(self):
        if len(self.cabins) > 0:
            if not (self.lowest_price and self.highest_price) or (self.lowest_price > self.highest_price):
                raise ValueError("Prices inconsistency")
        if len(self.cabins) == 1:
            if self.lowest_price != self.highest_price:
                raise ValueError("Prices inconsistency")
        if len(self.cabins) == 0:
            if self.lowest_price or self.highest_price:
                raise ValueError("Prices inconsistency")
        return self
    
    class Config:
        orm_mode = True

class ItineraryReservations(BaseModel):
    itinerary_name: str
    itinerary_id: Optional[UUID] = None
    count_reservations : int
    class Config:
        orm_mode = True

class LimitCruiseInfo(BaseModel):
    name_cruise : str
    cruise_id : UUID
    itinerary_id: UUID
    date: datetime
    count_reservations : int
    class Config:
        orm_mode = True

class destinationReservations(BaseModel):
    type_destination : str
    count_reservations : int
    class Config:
        orm_mode = True

class ReservationStats(BaseModel):
    cruises : List[LimitCruiseInfo]
    itineraries : List[ItineraryReservations]
    # destinations:  List[destinationReservations]
    # tot_res_div: int = Field(default=0)
    # tot_res_rom: int = Field(default=0)
    tot_res_month: dict[str, int] = Field(default_factory=dict)
    tot_res: int = Field(default=0)

    class Config:
        orm_mode = True

    @field_serializer("tot_res_month")
    def compute_tot_per_month(self, value, info):
        res = {}
        for cruise in self.cruises:
            month = cruise.date.strftime("%m")
            res[month] = res.get(month, 0) + cruise.count_reservations
        return res
    
    # @field_serializer("tot_res_div")
    # def compute_tot_div(self, value, info):
    #     return sum(it.count_reservations for it in self.destinations if it.type_destination == "Divertente")
    
    # @field_serializer("tot_res_rom")
    # def compute_tot_rom(self, value, info):
    #     return sum(it.count_reservations for it in self.destinations if it.type_destination == "Romantica")
    
    @field_serializer("tot_res")
    def compute_tot_res(self, value, info):
        return sum(cruise.count_reservations for cruise in self.cruises)
    
# per get all reservation marketing
class ReservationMarketingList(BaseModel):
    customer_email: EmailStr
    reservation_id: UUID
    name_cruise: str
    cabins: List[str]
    cancelled: bool
    price: decimal.Decimal
    class Config:
        orm_mode = True

class CabinLimitInfo(BaseModel):
    id : UUID
    num: str
    available : bool
    type_cabin : str
    class Config:
        orm_mode = True

# singola CROCIERA
class CabinReservations(BaseModel):
    name_cruise : str
    cruise_id : UUID
    cabins : List[CabinLimitInfo]
    tot_cabins : int = Field(default=0)
    booked_cabins : int = Field(default=0)
    available_cabins : int = Field(default=0)
    class Config:
        orm_mode = True
    @field_serializer("tot_cabins")
    def compute_tot_cabins(self, value, info):
        return len(self.cabins)
    @field_serializer("booked_cabins")
    def compute_booked_cabins(self, value, info):
        return len([c for c in self.cabins if c.available == False])
    @field_serializer("available_cabins")
    def compute_available_cabins(self, value, info):
        return len([c for c in self.cabins if c.available == True])