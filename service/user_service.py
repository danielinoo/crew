from schema.all_schemas import CountUser
from repository.user_repository import UserRepository
from service.base_service import BaseService
from database.database_manager import db_manager

rep = UserRepository()
class UserService(BaseService):
    def __init__(self):
        self.user_repository = UserRepository()
        super().__init__(self.user_repository)

    def count_user(self):
        with db_manager.get_session() as session:
            stats = self.user_repository.get_user_stats(session)

            result = CountUser(
                count=stats.total_users,
                count_active=stats.active_users,
                count_inactive=stats.inactive_users,
                admin_total=stats.total_admins,
                admin_active=stats.active_admins,
                admin_inactive=stats.inactive_admins,
                marketing_total=stats.total_marketing,
                marketing_active=stats.active_marketing,
                marketing_inactive=stats.inactive_marketing,
                customer_total=stats.total_customers,
                customer_active=stats.active_customers,
                customer_inactive=stats.inactive_customers
            )
            return result





