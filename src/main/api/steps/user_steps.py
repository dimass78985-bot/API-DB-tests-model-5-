from src.main.api.fixtures.user_fixture import create_user_request
from src.main.api.foundation.endpoint import Endpoint
from src.main.api.foundation.requesters.validated_crud_requester import ValidatedCrudRequester
from src.main.api.models.account_credit_request import AccountCreditRequest
from src.main.api.models.account_deposit_request import AccountDepositRequest
from src.main.api.models.account_transfer_request import AccountTransferRequest
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.credit_repay_request import CreditRepayRequest
from src.main.api.steps.base_steps import BaseSteps
from src.main.api.specs.responses_specs import ResponsesSpecs
from src.main.api.specs.request_specs import RequestSpec
from src.main.api.foundation.requesters.crud_requester import CrudRequester
from src.main.api.models.create_user_request import CreateUserRequestCredit


class UserSteps(BaseSteps):
    def create_user_account(self, create_user_request: CreateUserRequest):
        response = ValidatedCrudRequester(
            RequestSpec.auth_headers(username=create_user_request.username, password=create_user_request.password),
            Endpoint.USER_CREATE_ACCOUNT,
            ResponsesSpecs.request_created()
        ).post()

        return response

    def account_deposit_valid(
            self, account_deposit_request: AccountDepositRequest,
            create_user_request: CreateUserRequest):
        response = ValidatedCrudRequester(
            RequestSpec.auth_headers(username=create_user_request.username, password=create_user_request.password),
            Endpoint.ACCOUNT_DEPOSTITE,
            ResponsesSpecs.request_ok()
        ).post(account_deposit_request)
        return response

    def account_deposit_invalid(
            self, account_deposit_request: AccountDepositRequest,
            create_user_request: CreateUserRequest):
        response = CrudRequester(
            RequestSpec.auth_headers(username=create_user_request.username, password=create_user_request.password),
            Endpoint.ACCOUNT_DEPOSTITE,
            ResponsesSpecs.request_bad()
        ).post(account_deposit_request)
        return response

    def get_transactions(self, user_id: int, create_user_request: CreateUserRequest,):
        response = ValidatedCrudRequester(
            RequestSpec.auth_headers(username=create_user_request.username, password=create_user_request.password),
            Endpoint.GET_ACCOUNT_TRANSACTONS,
            ResponsesSpecs.request_ok()
        ).get(user_id)
        return response

    def user_account_transfer_valid(
            self, account_transfer_request: AccountTransferRequest,
            create_user_request: CreateUserRequest):
        response = ValidatedCrudRequester(
            RequestSpec.auth_headers(username=create_user_request.username, password=create_user_request.password),
            Endpoint.USER_ACCOUNT_TRANSFER,
            ResponsesSpecs.request_ok()
        ).post(account_transfer_request)
        return response

    def user_account_transfer_invalid(
            self, account_transfer_request: AccountTransferRequest,
            create_user_request: CreateUserRequest):
        CrudRequester(
            RequestSpec.auth_headers(username=create_user_request.username, password=create_user_request.password),
            Endpoint.USER_ACCOUNT_TRANSFER,
            ResponsesSpecs.request_bad()
        ).post(account_transfer_request)

    def credit_valid(self, account_credit_request: AccountCreditRequest, create_user_request: CreateUserRequestCredit):
        response = ValidatedCrudRequester(
            RequestSpec.auth_headers(username=create_user_request.username, password=create_user_request.password),
            Endpoint.USER_ACCOUNT_CREDIT,
            ResponsesSpecs.request_created()
        ).post(account_credit_request)
        return response

    def credit_invalid(
            self, account_credit_request: AccountCreditRequest,
            create_user_request: CreateUserRequestCredit):
        CrudRequester(
            RequestSpec.auth_headers(username=create_user_request.username, password=create_user_request.password),
            Endpoint.USER_ACCOUNT_CREDIT,
            ResponsesSpecs.request_forbidden()
        ).post(account_credit_request)

    def credit_repay_valid(
            self, credit_repay_request: CreditRepayRequest,
            create_user_request: CreateUserRequestCredit):
        response = ValidatedCrudRequester(
            RequestSpec.auth_headers(username=create_user_request.username, password=create_user_request.password),
            Endpoint.CREDIT_REPAY,
            ResponsesSpecs.request_ok()
        ).post(credit_repay_request)
        return response

    def credit_repay_invalid(
            self, credit_repay_request: CreditRepayRequest,
            create_user_request: CreateUserRequestCredit):
        CrudRequester(
            RequestSpec.auth_headers(username=create_user_request.username, password=create_user_request.password),
            Endpoint.CREDIT_REPAY,
            ResponsesSpecs.request_unprocessable_content()
        ).post(credit_repay_request)

    def credit_history(self, create_user_request: CreateUserRequestCredit):
        response = ValidatedCrudRequester(
            RequestSpec.auth_headers(username=create_user_request.username, password=create_user_request.password),
            Endpoint.CREDIT_HISTORY,
            ResponsesSpecs.request_ok()
        ).get()
        return response
