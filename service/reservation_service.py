from repository.reservation_repository import ReservationRepository
from service.base_service import BaseService


class ReservationService(BaseService):
    def __init__(self):
        self.reservation_repository = ReservationRepository()
        super().__init__(self.reservation_repository)