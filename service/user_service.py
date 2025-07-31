from schema.all_schemas import CountUser
from repository.user_repository import UserRepository
from service.base_service import BaseService
from database.database_manager import db_manager

class UserService(BaseService):
    def __init__(self):
        self.user_repository = UserRepository()
        super().__init__(self.user_repository)

    def count_user(self):
       with db_manager.get_session() as session:
            users = self.user_repository.get_all(session)
            tot_users = len(users)
            admin_users = 0
            marketing_users = 0
            customer_users = 0
            for user in users:
                if user.type_user == 'admin':
                    admin_users += 1
                elif user.type_user == 'marketing':
                    marketing_users += 1
                else:
                    customer_users += 1

            result = CountUser(
                count= tot_users,
                admin = admin_users,
                marketing = marketing_users,
                customer = customer_users
            )
            return result
        






