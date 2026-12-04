from src.main.api.foundation.endpoint import Endpoint
from src.main.api.foundation.requesters.validated_crud_requester import ValidatedCrudRequester
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.steps.base_steps import BaseSteps
from src.main.api.specs.responses_specs import ResponsesSpecs
from src.main.api.specs.request_specs import RequestSpec
from src.main.api.foundation.requesters.crud_requester import CrudRequester


class AdminSteps(BaseSteps):
    def create_user(self, create_user_request: CreateUserRequest):
        response = ValidatedCrudRequester(
            RequestSpec.auth_headers(username="admin", password="123456"),
            Endpoint.ADMIN_CREATE_USER,
            ResponsesSpecs.request_ok()
        ).post(create_user_request)

        self.created_obj.append(response)
        return response

    def create_user_invalid(self, create_user_request: CreateUserRequest):
        CrudRequester(
            RequestSpec.auth_headers(username="admin", password="123456"),
            Endpoint.ADMIN_CREATE_USER,
            ResponsesSpecs.request_bad()
        ).post(create_user_request)

    def delete_user(self, user_id: int):
        CrudRequester(
            RequestSpec.auth_headers(username="admin", password="123456"),
            Endpoint.ADMIN_DELETE_USER,
            ResponsesSpecs.request_ok()
        ).delete(user_id)
