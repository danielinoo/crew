from fastapi import HTTPException
from pydantic import ValidationError
from schema.all_schemas import CountUser, FilterUser, UserInfo
from repository.user_repository import UserRepository
from service.base_service import BaseService
from database.database_manager import db_manager

rep = UserRepository()

class UserService(BaseService):
    def __init__(self):
        self.user_repository = rep
        super().__init__(self.user_repository)

    def count_user(self):
        with db_manager.get_session() as session:
            try:
                stats = self.user_repository.get_user_stats(session)
                return CountUser.model_validate({
                    "count": stats.total_users,
                    "count_active": stats.active_users,
                    "count_inactive": stats.inactive_users,
                    "admin_total": stats.total_admins,
                    "admin_active": stats.active_admins,
                    "admin_inactive": stats.inactive_admins,
                    "marketing_total": stats.total_marketing,
                    "marketing_active": stats.active_marketing,
                    "marketing_inactive": stats.inactive_marketing,
                    "customer_total": stats.total_customers,
                    "customer_active": stats.active_customers,
                    "customer_inactive": stats.inactive_customers
                })
            except ValidationError:
                raise HTTPException(status_code=422)

    def filter_user(self, filters: FilterUser) :
        with db_manager.get_session() as session:
            try: 
                users = self.user_repository.filter_user(session, user_type=filters.type_user,column_search=filters.column_search, text=filters.text, column_sort=filters.column_sort, ascending=filters.order)
                return [UserInfo.model_validate({
                    "id": user.id,
                    "email": user.email,
                    "type_user": user.type_user,
                    "is_enabled": user.is_enabled
                }, from_attributes=True) for user in users]
            except ValidationError:
                raise HTTPException(status_code=422)