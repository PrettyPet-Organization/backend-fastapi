from sqlalchemy import MetaData
from sqlalchemy.orm import DeclarativeBase


metadata_obj = MetaData()


class BaseORM(DeclarativeBase):
    pass
