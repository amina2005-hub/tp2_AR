from dataclasses import dataclass
from typing import List

@dataclass(frozen=True)
class ValidationError:
    field: str
    code: str
    message: str

class Validator:
    """Classe de base — interface commune."""
    def validate(self, data: dict) -> List[ValidationError]:
        raise NotImplementedError

class RangeValidator(Validator):
    def __init__(self, field: str, min_val: float, max_val: float):
        self.field, self.min_val, self.max_val = field, min_val, max_val

    def validate(self, data: dict) -> List[ValidationError]:
        val = data.get(self.field)
        if val is None:
            return []
        if not isinstance(val, (int, float)):
            return [ValidationError(self.field, "TYPE_ERROR",
                    f"{self.field} doit être un nombre")]
        if not (self.min_val <= val <= self.max_val):
            return [ValidationError(self.field, "OUT_OF_RANGE",
                    f"{self.field}={val} hors [{self.min_val}, {self.max_val}]")]
        return []

class ConsistencyValidator(Validator):
    def validate(self, data: dict) -> List[ValidationError]:
        errors = []
        if data.get("pump_status") == "on" and data.get("irrigation_l_min", 0) <= 0:
            errors.append(ValidationError("irrigation_l_min", "INCONSISTENT",
                "Pompe active mais irrigation_l_min <= 0"))
        return errors

class RequiredFieldsValidator(Validator):
    def __init__(self, fields: List[str]):
        self.fields = fields

    def validate(self, data: dict) -> List[ValidationError]:
        errors = []
        for f in self.fields:
            if f not in data or data[f] is None or data[f] == "":
                errors.append(ValidationError(f, "MISSING",
                    f"Le champ '{f}' est obligatoire"))
        return errors

def run_validators(data: dict, validators: List[Validator]) -> List[ValidationError]:
    errors = []
    for v in validators:
        errors.extend(v.validate(data))
    return errors