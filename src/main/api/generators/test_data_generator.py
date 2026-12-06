import random


class TestDataGenerator:

    @staticmethod
    def generate_transfer_amount(balance_from: float) -> int:
        return random.randint(500, int(balance_from))

    @staticmethod
    def generate_invalid_deposit_amount() -> int:
        return random.randint(0, 999)

    @staticmethod
    def generate_invalid_transfer_amount() -> int:
        return random.randint(0, 499)

    @staticmethod
    def generate_credit_amount() -> int:
        return random.randint(5000, 15000)

    @staticmethod
    def generate_credit_term() -> int:
        return random.choice([6, 12, 18, 24])
