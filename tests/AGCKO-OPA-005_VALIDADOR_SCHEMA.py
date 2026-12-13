# AGCKO-OPA-005 | 0.2.0 | DRAFT_INTERNAL
# Structural admission only. Never use this result as ALLOW. No default injection.
import json
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker
class SchemaValidator:
    def __init__(self, schema_path):
        self.schema = json.loads(Path(schema_path).read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(self.schema)
        self.validator = Draft202012Validator(self.schema, format_checker=FormatChecker())
    def validate(self, payload):
        # Do not include instance values in errors: avoid exposing secrets.
        errors = sorted(self.validator.iter_errors(payload), key=lambda e: (tuple(map(str,e.absolute_path)),str(e.validator)))
        return {"valid": not errors, "errors": [{"path": list(e.absolute_path), "rule": e.validator} for e in errors]}
