from typing import Optional, Type
from dataclasses import dataclass
from enum import Enum

from src.main.api.models.create_account_response import CreateAccountResponse
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.create_user_response import CreateUserResponse
from src.main.api.models.credit_history_response import CreditHistoryResponse
from src.main.api.models.credit_repay_request import CreditRepayRequest
from src.main.api.models.credit_repay_response import CreditRepayResponse
from src.main.api.models.login_user_request import LoginUserRequest
from src.main.api.models.login_user_response import LoginUserResponse
from src.main.api.models.account_deposit_request import AccountDepositRequest
from src.main.api.models.account_deposit_response import AccountDepositResponse
from src.main.api.models.get_transaction_response import GetTransactionResponse
from src.main.api.models.account_credit_request import AccountCreditRequest
from src.main.api.models.account_credit_response import AccountCreditResponse
from src.main.api.models.account_transfer_request import AccountTransferRequest
from src.main.api.models.account_transfer_response import AccountTransferResponse
from src.main.api.models.base_model import BaseModel


@dataclass
class EndpointConfiguration:
    url: str
    request_model: Optional[Type[BaseModel]]
    response_model: Optional[Type[BaseModel]]


class Endpoint(Enum):
    ADMIN_CREATE_USER = EndpointConfiguration(
        request_model=CreateUserRequest,
        url='/admin/create',
        response_model=CreateUserResponse
    )

    ADMIN_DELETE_USER = EndpointConfiguration(
        request_model=None,
        url='/admin/users',
        response_model=None
    )

    LOGIN = EndpointConfiguration(
        request_model=LoginUserRequest,
        url='/auth/token/login',
        response_model=LoginUserResponse
    )

    USER_CREATE_ACCOUNT = EndpointConfiguration(
        request_model=None,
        url='/account/create',
        response_model=CreateAccountResponse
    )

    ACCOUNT_DEPOSTITE = EndpointConfiguration(
        request_model=AccountDepositRequest,
        url='/account/deposit',
        response_model=AccountDepositResponse
    )

    GET_ACCOUNT_TRANSACTONS = EndpointConfiguration(
        request_model=None,
        url='/account/transactions',
        response_model=GetTransactionResponse
    )

    USER_ACCOUNT_TRANSFER = EndpointConfiguration(
        request_model=AccountTransferRequest,
        url='/account/transfer',
        response_model=AccountTransferResponse
    )

    USER_ACCOUNT_CREDIT = EndpointConfiguration(
        request_model=AccountCreditRequest,
        url='/credit/request',
        response_model=AccountCreditResponse
    )

    CREDIT_REPAY = EndpointConfiguration(
        request_model=CreditRepayRequest,
        url='/credit/repay',
        response_model=CreditRepayResponse
    )

    CREDIT_HISTORY = EndpointConfiguration(
        request_model=None,
        url='/credit/history',
        response_model=CreditHistoryResponse
    )
