"""Export the API contract and an importable collection of example requests."""

import json

from src.api.main import app
from src.screener.engine import ROOT

EXAMPLES = {
    "ticker": "TCS",
    "sector": "Information%20Technology",
    "group_name": "IT%20Services",
}


def as_openapi_30(value):
    """Rewrite schema forms emitted by this API that differ between 3.1 and 3.0."""
    if isinstance(value, list):
        return [as_openapi_30(item) for item in value]
    if not isinstance(value, dict):
        return value
    result = {key: as_openapi_30(item) for key, item in value.items()}
    variants = result.get("anyOf", [])
    if len(variants) == 2 and {"type": "null"} in variants:
        non_null = next(item for item in variants if item != {"type": "null"})
        result.pop("anyOf")
        result.update(non_null)
        result["nullable"] = True
    return result


def export():
    """Write the OpenAPI 3.0.3 document and a Postman v2.1 collection."""
    schema = as_openapi_30(app.openapi())
    schema["openapi"] = "3.0.3"
    schema["servers"] = [{"url": "http://localhost:8000"}]
    items = []
    for path, methods in schema["paths"].items():
        uri = path.format(**EXAMPLES)
        for method, operation in methods.items():
            suffix = "?min_roe=15&max_de=1" if uri == "/api/v1/screener" else ""
            items.append(
                {
                    "name": operation["summary"],
                    "request": {
                        "method": method.upper(),
                        "url": "{{base_url}}" + uri + suffix,
                    },
                }
            )
    collection = {
        "info": {
            "name": "Nifty 100 API",
            "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        },
        "variable": [{"key": "base_url", "value": "http://localhost:8000"}],
        "item": items,
    }
    for name, content in [("openapi", schema), ("postman_collection", collection)]:
        (ROOT / "docs" / f"{name}.json").write_text(
            json.dumps(content, indent=2), encoding="utf-8"
        )


if __name__ == "__main__":
    export()
