"""SQLAlchemy ORM model for the Employee table."""

from __future__ import annotations

from sqlalchemy import CheckConstraint, Column, Integer, String, create_engine
from sqlalchemy.orm import DeclarativeBase, Session


class Base(DeclarativeBase):
    pass


class Employee(Base):
    __tablename__ = "employees"

    employee_id     = Column(Integer, primary_key=True, autoincrement=True)
    name            = Column(String(100), nullable=False, index=True)
    age             = Column(Integer, nullable=False)
    department      = Column(String(50), nullable=False, index=True)
    # SEMANTIC BRIDGE: value must match normalised Chroma metadata.location
    office_location = Column(String(100), nullable=False, index=True)

    __table_args__ = (
        CheckConstraint("age >= 22 AND age <= 65", name="age_range"),
    )

    def __repr__(self) -> str:
        return (
            f"Employee(id={self.employee_id}, name={self.name!r}, "
            f"dept={self.department!r}, loc={self.office_location!r})"
        )


def get_sync_engine(database_url: str):
    """Return a SQLAlchemy sync engine (for seeding and migrations)."""
    # aiosqlite URL -> convert to sync sqlite URL for sync operations
    sync_url = database_url.replace("sqlite+aiosqlite", "sqlite")
    return create_engine(sync_url, echo=False)


def init_db(database_url: str) -> None:
    """Create all tables if they don't exist."""
    engine = get_sync_engine(database_url)
    Base.metadata.create_all(engine)
