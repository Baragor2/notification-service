from abc import ABC, abstractmethod
from typing import TypeVar

from sqlalchemy.orm import DeclarativeBase

from app.extensions import db

Model = TypeVar("Model", bound=DeclarativeBase)


class BaseCrudRepository[Model](ABC):
    @abstractmethod
    def get(self, pk: str) -> Model | None: ...

    @abstractmethod
    def all(self) -> list[Model]: ...

    @abstractmethod
    def save(self, instance: Model) -> Model: ...

    @abstractmethod
    def delete(self, instance: Model) -> None: ...


class SqlAlchemyCrudRepository[Model](BaseCrudRepository[Model]):
    model: type[Model]

    def get(self, pk: str) -> Model | None:
        return db.session.get(self.model, pk)

    def all(self) -> list[Model]:
        return list(db.session.scalars(db.select(self.model)).all())

    def save(self, instance: Model) -> Model:
        db.session.add(instance)
        db.session.commit()
        return instance

    def delete(self, instance: Model) -> None:
        db.session.delete(instance)
        db.session.commit()
