import requests

from src.main.api.models.get_transaction_response import GetTransactionResponse
from src.main.api.requests.requester import Requester
from requests import Response
from http import HTTPStatus


class GetTransactionRequester(Requester):
    def get(self, account_id: int) -> GetTransactionResponse | Response:
        url = f'{self.base_url}/account/transactions/{account_id}'
        response = requests.get(
            url=url,
            headers=self.headers)

        self.response_spec(response)
        if response.status_code == HTTPStatus.OK:
            return GetTransactionResponse(**response.json())
        return response
