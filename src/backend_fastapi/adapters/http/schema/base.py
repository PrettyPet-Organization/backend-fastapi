from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel


class BaseSchemaCamelCase(BaseModel):
    """Base model converting `snake_case` fields to `camelCase` aliases.

    Uses Pydantic's `alias_generator` to ensure bidirectional
    conversion between `snake_case` (Python) and `camelCase` (JSON).
    """

    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)
