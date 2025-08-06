
from typing import List, Optional
from sqlalchemy import case, func
from sqlalchemy.orm import Session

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
