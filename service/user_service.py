from repository.user_repository import UserRepository
from service.base_service import BaseService


class UserService(BaseService):
    def __init__(self):
        self.user_repository = UserRepository()
        super().__init__(self.user_repository)