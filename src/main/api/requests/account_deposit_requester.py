import requests
from http import HTTPStatus
from src.main.api.models.account_deposit_response import AccountDepositResponse
from src.main.api.models.account_deposit_request import AccountDepositRequest
from src.main.api.requests.requester import Requester
from requests import Response


class AccountDepositRequester(Requester):
    def post(self, account_deposit_request: AccountDepositRequest) -> AccountDepositResponse | Response:
        url = f'{self.base_url}/account/deposit'
        response = requests.post(
            url=url,
            json=account_deposit_request.model_dump(),
            headers=self.headers)
        self.response_spec(response)
        if response.status_code in [HTTPStatus.OK, HTTPStatus.CREATED]:
            return AccountDepositResponse(**response.json())
        return response
