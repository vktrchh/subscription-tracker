
from uuid import UUID, uuid4


class UUIDGenerator:
    """
    Реализация IdGenerator на основе UUID.
    """

    def generate(self) -> UUID:
        return uuid4()
