
from typing import Optional
from sqlalchemy import asc, case, desc, func,inspect
from sqlalchemy.orm import Session ,load_only

from models.user import User
from repository.base_repository  import BaseRepository


class UserRepository(BaseRepository[User]):
    #prova
    def __init__(self):
        super().__init__(User) 

    def get_by_email(self, session: Session, email: str) -> Optional[User]:
        return session.query(self.model).filter(self.model.email == email).first()
    
    def get_user_stats(self, session: Session):
        user_type = User.type_user

        return session.query(
            func.count().label("total_users"),

            func.count(case((user_type == 'admin', 1))).label("total_admins"),
            func.count(case(((user_type == 'admin') & (User.is_enabled == True), 1))).label("active_admins"),
            func.count(case(((user_type == 'admin') & (User.is_enabled == False), 1))).label("inactive_admins"),

            func.count(case((user_type == 'marketing', 1))).label("total_marketing"),
            func.count(case(((user_type == 'marketing') & (User.is_enabled == True), 1))).label("active_marketing"),
            func.count(case(((user_type == 'marketing') & (User.is_enabled == False), 1))).label("inactive_marketing"),

            func.count(case((user_type == 'customer', 1))).label("total_customers"),
            func.count(case(((user_type == 'customer') & (User.is_enabled == True), 1))).label("active_customers"),
            func.count(case(((user_type == 'customer') & (User.is_enabled == False), 1))).label("inactive_customers"),

            func.count(case((User.is_enabled == True, 1))).label("active_users"),
            func.count(case((User.is_enabled == False, 1))).label("inactive_users"),
        ).one()
    
    def filter_user(
            self,
            session: Session,
            user_type: Optional[str] = None,
            column_sort: Optional[str] = None,
            ascending: bool = True,
            column_search: Optional[str] = None,
            text: Optional[str] = None,
            skip: int = 0,
            limit: int = 100
        ):
            
            columns = [getattr(self.model, c.key) for c in inspect(self.model).mapper.column_attrs]
            query = session.query(self.model).options(load_only(*columns))
            if user_type:
                query = query.filter(self.model.type_user == user_type)

            if column_search and text is not None:
                if not hasattr(self.model, column_search):
                    raise ValueError(f"Model {self.model.__name__} has no column '{column_search}'")
                column_attr = getattr(self.model, column_search)
                search_pattern = f"%{text}%"
                query = query.filter(column_attr.ilike(search_pattern))

            if column_sort:
                if not hasattr(self.model, column_sort):
                    raise ValueError(f"Model {self.model.__name__} has no column '{column_sort}'")
                sort_attr = getattr(self.model, column_sort)
                order_func = asc if ascending else desc
                query = query.order_by(order_func(sort_attr))

            query = query.offset(skip).limit(limit)

            return query.all()

    def get_email(self, session: Session, user_id):
        result = session.query(self.model.email).filter(user_id == self.model.id).first()
        return result[0] if result else None