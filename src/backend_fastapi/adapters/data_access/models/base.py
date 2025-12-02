from sqlalchemy import MetaData
from sqlalchemy.orm import DeclarativeBase, registry


mapper_registry = registry()


metadata_obj = MetaData()


class BaseORM(DeclarativeBase):
    pass
