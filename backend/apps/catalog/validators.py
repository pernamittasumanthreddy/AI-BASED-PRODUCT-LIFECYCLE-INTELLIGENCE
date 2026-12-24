"""Validator for dynamic ProductCategory custom attribute JSON schemas."""


def validate_custom_attributes(attributes: dict, schema: dict) -> list[str]:
    """Return a list of validation error messages for custom attributes against schema."""
    if not isinstance(attributes, dict):
        return ["custom_attributes must be a JSON object."]
    if not isinstance(schema, dict) or not schema:
        return []

    errors = []
    for key, value in attributes.items():
        if key not in schema:
            continue
        expected = str(schema[key]).lower()
        if expected == "string" and not isinstance(value, str):
            errors.append(f"Field '{key}' must be a string.")
        elif expected in ("number", "float", "int") and (isinstance(value, bool) or not isinstance(value, (int, float))):
            errors.append(f"Field '{key}' must be numeric.")
        elif expected in ("bool", "boolean") and not isinstance(value, bool):
            errors.append(f"Field '{key}' must be a boolean.")
    return errors
