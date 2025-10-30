from decimal import Decimal
import decimal
from uuid import UUID
from fastapi import HTTPException
from pydantic import ValidationError
from repository.customer_repository import CustomerRepository
from repository.reservation_repository import ReservationRepository
from repository.user_repository import UserRepository
from service.base_service import BaseService
from database.database_manager import db_manager
from schema.all_schemas import AllReservationInfo, BaseCruiseSchema, CustomerReservationInfo, CustomerDB, FilterInput, LoggedCustomerDetails, TotalCustomerSchema
from dateutil import parser

user_repository = UserRepository()

class CustomerService(BaseService):

  def __init__(self): 
    self.customer_repository = CustomerRepository()
    self.reservation_repository = ReservationRepository()
    self.user_repository = user_repository
    super().__init__(self.customer_repository)
  
  def create(self, user_id: UUID, name_customer, surname, date_birth, address_customer):
    with db_manager.get_session() as session:
      try:
        parsed_date_birth = parser.parse(date_birth).date()
        customer = CustomerDB(
          id = user_id,
          name_customer = name_customer,
          surname = surname,
          date_birth = parsed_date_birth,
          address_customer = address_customer,
        )
        complete_customer = self.customer_repository.create(session, **customer.model_dump())  
        if complete_customer is None: raise TypeError        
        return complete_customer
      except TypeError as e:
        raise HTTPException(status_code=422)
      
  def query_lite_res(self, customer_id: UUID):
    with db_manager.get_session() as session:
        try:
            reservations = self.customer_repository.query_lite_res(session, customer_id)
            if reservations is None:
                raise TypeError
            results = [
                CustomerReservationInfo.model_validate({
                    "customer_id": res.customer.id,
                    "name_customer": res.customer.name_customer,
                    "reservation_id": res.id,
                    "name_cruise": res.cruise.name_cruise,
                    "cruise_id": res.cruise.id,
                    "cabins": [{
                        "id": cabin.id,
                        "num": cabin.num,
                        "ship_id": cabin.ship_id,
                        "type_cabin": cabin.type_cabin,
                        "num_places": cabin.num_places,
                        "price": None,
                        "is_enabled": cabin.is_enabled
                    } for cabin in res.cabins],
                    "cancelled": bool(res.cancelled) if res.cancelled is not None else False,
                    "cancelled_at": res.cancelled_at,
                    "price": self.reservation_repository.get_total_price(session, res.id)
                })
                for res in reservations
            ]
            for r in results:
                print(r.model_dump())
            return results
        except ValidationError as e:
            raise HTTPException(status_code=422, detail=e.errors())
        except (TypeError, AttributeError) as e:
            raise HTTPException(status_code=422, detail=str(e))
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

  def get_reservations_list(self, customer_id: UUID):
    with db_manager.get_session() as session:
      try:
        reservations = self.reservation_repository.get_customer_reservations(session, customer_id)
        if reservations is None: raise TypeError
        return [AllReservationInfo.model_validate({
          "id": res.id,
          "cruise": {
            "id": res.cruise.id,
            "name_cruise": res.cruise.name_cruise,
            "date_start": res.cruise.date_start,
            "date_end": res.cruise.date_end,
            "type_cruise": res.cruise.type_cruise,
            "img_url": res.cruise.img_url,
            "is_enabled": res.cruise.is_enabled
          },
          "price": self.reservation_repository.get_total_price(session, res.id),
          "status": "Cancelled" if res.cancelled else "Active"
        }, from_attributes=True) for res in reservations]
      except (ValidationError, TypeError, AttributeError) as e:
        raise HTTPException(status_code=422)
      except Exception as e:
        raise HTTPException(status_code=500)    

  def get_customer_details(self, customer_id: UUID):
    with db_manager.get_session() as session:
      try: 
        user = self.user_repository.get_by_id(session, customer_id)
        if user is None: raise TypeError("Invalid response")
        customer = self.customer_repository.get_by_id(session, customer_id)
        if customer is None: raise TypeError("Invalid response")
        return TotalCustomerSchema.model_validate({
          "id": user.id,
          "email": user.email,
          "type_user": user.type_user,
          "name_customer": customer.name_customer,
          "surname": customer.surname,
          "date_birth": customer.date_birth,
          "address_customer": customer.address_customer,
          "is_enabled": customer.is_enabled,
          "created_at": user.created_at,
          "updated_at": user.updated_at
        })
      except (ValidationError, TypeError, AttributeError) as e:
        raise HTTPException(status_code=422)
      except Exception as e:
        raise HTTPException(status_code=500)
      
  def get_logged_customer_details(self, customer_id: UUID):
    with db_manager.get_session() as session:
      try: 
        user = self.user_repository.get_by_id(session, customer_id)
        if user is None: raise TypeError("Invalid response")
        customer = self.customer_repository.get_by_id(session, customer_id)
        if customer is None: raise TypeError("Invalid response")
        return LoggedCustomerDetails.model_validate({
          "id": user.id,
          "email": user.email,
          "name_customer": customer.name_customer,
          "surname": customer.surname,
          "date_birth": customer.date_birth,
          "address_customer": customer.address_customer,
          "created_at": user.created_at,
          "updated_at": customer.updated_at,
          "reservations": self.reservation_repository.logged_customer_res_count(session, customer_id)
        })
      except (ValidationError, TypeError, AttributeError) as e:
        raise HTTPException(status_code=422)
      except Exception as e:
        raise HTTPException(status_code=500)

  def put_update(self, customer_id: UUID, updatedData):
    with db_manager.get_session() as session:
      try: 
        user = self.user_repository.get_by_id(session, customer_id)
        if user is None: raise TypeError("Invalid response")
        customer = self.customer_repository.update(session, customer_id, **updatedData.model_dump())
        if customer is None: raise TypeError
        return LoggedCustomerDetails.model_validate({
          "id": user.id,
          "email": user.email,
          "name_customer": customer.name_customer,
          "surname": customer.surname,
          "date_birth": customer.date_birth,
          "address_customer": customer.address_customer,
          "created_at": user.created_at,
          "updated_at": customer.updated_at,
          "reservations": self.reservation_repository.logged_customer_res_count(session, customer_id)
        })
      except (ValidationError, TypeError, AttributeError) as e:
        raise HTTPException(status_code=422)
      except Exception as e:
        raise HTTPException(status_code=500)
        
  def get_filter_reservations_list(self, customer: UUID, filters: FilterInput):
      with db_manager.get_session() as session:
          try:
              ascending = filters.order != "desc"
              reservations = self.reservation_repository.filter_reservations(
                  session,
                  customer_id=customer,
                  column_sort=filters.column_sort if filters.column_sort != "price" else None,
                  ascending=ascending,
              )
              if not reservations:
                  return []

              result = []

              for res in reservations:
                  # Calcolo prezzo
                  price = self.reservation_repository.get_total_price(session, res.id)
                  price = Decimal(str(price or 0))

                  cruise_schema = BaseCruiseSchema.model_validate({
                      "id": res.cruise.id,
                      "name_cruise": res.cruise.name_cruise,
                      "date_start": res.cruise.date_start,
                      "date_end": res.cruise.date_end,
                      "type_cruise": res.cruise.type_cruise,
                      "img_url": res.cruise.img_url,
                      "is_enabled": res.cruise.is_enabled,
                  })

                  reservation_data = {
                      "id": res.id,
                      "cruise": cruise_schema,
                      "price": price,
                      "status": "Cancelled" if res.cancelled else "Active",
                  }
                  result.append(AllReservationInfo.model_validate(reservation_data))

              # Ordinamento manuale per prezzo
              if filters.column_sort == "price":
                  result.sort(key=lambda r: r.price, reverse=not ascending)

              return result

          except ValidationError as e:
              print("ValidationError:", e)
              raise HTTPException(status_code=422, detail=str(e))
          except (TypeError, AttributeError) as e:
              print("AttributeError/TypeError:", e)
              raise HTTPException(status_code=422, detail=str(e))
          except Exception as e:
              print("Generic error:", e)
              raise HTTPException(status_code=500, detail=str(e))
