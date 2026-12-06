import uuid
from typing import Any, get_type_hints, get_origin, Annotated, get_args
import rstr
import random

from src.main.api.generators.creation_rule import CreationRule


class RandomModelGenerator:
    @staticmethod
    def generate(cls: type) -> Any:
        type_hints = get_type_hints(cls, include_extras=True)
        init_data = {}
        for field_name, annotated_type in type_hints.items():
            rule = None
            actual_type = annotated_type

            if get_origin(actual_type) is Annotated:
                actual_type, *annotations = get_args(annotated_type)
                for ann in annotations:
                    if isinstance(ann, CreationRule):
                        rule = ann

            if rule:
                value = RandomModelGenerator._generate_from_regex(rule.regex, actual_type)
            else:
                value = RandomModelGenerator.generate_value(actual_type)

            init_data[field_name] = value

        return cls(**init_data)

    @staticmethod
    def _generate_from_regex(regex: str, field_type: type) -> Any:
        generated = rstr.xeger(regex)
        if field_type is int:
            return int(generated)
        if field_type is float:
            return float(generated)
        return generated

    @staticmethod
    def generate_value(field_type: type) -> Any:
        if field_type is str:
            return str(uuid.uuid4())[:8]
        elif field_type is int:
            return random.randint(1, 9999)
        elif field_type is float:
            return round(random.uniform(0, 100), 2)
        elif field_type is bool:
            return random.choice([True, False])
        elif field_type is list:
            return [str(uuid.uuid4())[:5]]
        elif isinstance(field_type, type):
            return RandomModelGenerator.generate(field_type)
        return None

    @staticmethod
    def generate_by_rule(annotated_type: type) -> Any:
        if get_origin(annotated_type) is not Annotated:
            raise ValueError("Поле должно иметь тип Annotated")

        actual_type, *annotations = get_args(annotated_type)

        for ann in annotations:
            if isinstance(ann, CreationRule):
                return RandomModelGenerator._generate_from_regex(
                    ann.regex, actual_type
                )

        raise ValueError("Для поля не найден CreationRule")

    @staticmethod
    def generate_field(model: type, field_name: str) -> Any:
        type_hints = get_type_hints(model, include_extras=True)

        if field_name not in type_hints:
            raise ValueError(f"Поле {field_name} не найдено в модели {model.__name__}")

        return RandomModelGenerator.generate_by_rule(type_hints[field_name])