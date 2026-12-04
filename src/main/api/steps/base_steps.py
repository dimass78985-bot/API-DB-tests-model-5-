from typing import List, Any
from src.main.api.foundation.endpoint import Endpoint
from src.main.api.foundation.requesters.validated_crud_requester import ValidatedCrudRequester
from src.main.api.models.login_user_request import LoginUserRequest
from src.main.api.specs.responses_specs import ResponsesSpecs
from src.main.api.specs.request_specs import RequestSpec


class BaseSteps:
    def __init__(self, created_obj: List[Any]):
        self.created_obj = created_obj

    def login(self, login_user_request: LoginUserRequest):
        response = ValidatedCrudRequester(
            RequestSpec.unauth_headers(),
            Endpoint.LOGIN,
            ResponsesSpecs.request_ok()
        ).post(login_user_request)
        return response
