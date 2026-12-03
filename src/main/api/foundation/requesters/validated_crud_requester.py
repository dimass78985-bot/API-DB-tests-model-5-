import allure

from src.main.api.configs.config import Config
from src.main.api.foundation.http_requester import HttpRequester
from src.main.api.foundation.requesters.crud_requester import CrudRequester
from src.main.api.models.base_model import BaseModel


class ValidatedCrudRequester(HttpRequester):
    def __init__(self, request_spec, endpoint, response_spec):
        super().__init__(request_spec, endpoint, response_spec)
        self.crud_request_spec = CrudRequester(
            request_spec=request_spec,
            endpoint=endpoint,
            response_spec=response_spec
        )

    def post(self, model: BaseModel | None = None) -> BaseModel:
        response = self.crud_request_spec.post(model)
        model_name = self.endpoint.value.response_model.__name__
        with allure.step(f"POST {Config.fetch("backendURL")}{self.endpoint.value.url} and Validated Model{model_name}"):
            allure.attach(
                model_name,
                name="Модель ответа",
                attachment_type=allure.attachment_type.TEXT
            )

        self.response_spec(response)
        return self.endpoint.value.response_model.model_validate(response.json())

    def delete(self, user_id: int):
        response = self.crud_request_spec.delete(user_id)
        self.response_spec(response)
        return self.endpoint.value.response_model.model_validate(response.json())

    def get(self, user_id: int | None = None):
        response = self.crud_request_spec.get(user_id)
        self.response_spec(response)
        return self.endpoint.value.response_model.model_validate(response.json())
