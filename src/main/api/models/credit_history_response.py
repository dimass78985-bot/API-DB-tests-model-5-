from src.main.api.models.base_model import BaseModel


class CreditsItems(BaseModel):
    creditId: int
    accountId: int
    amount: float
    termMonths: int
    balance: float
    createdAt: str


class CreditHistoryResponse(BaseModel):

    userId: int
    credits: list[CreditsItems]

    def get_credit_by_id(self, credit_id: int) -> CreditsItems:
        return next(
            credit for credit in self.credits
            if credit.creditId == credit_id
        )
