"""
Seed 500 employee rows across 10 office locations.
Run from project root: python scripts/seed_employees.py
"""

from __future__ import annotations

import random
import sys
from pathlib import Path

# Allow imports from project root
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from faker import Faker
from sqlalchemy.orm import Session

from constants import DEPARTMENTS, LOCATIONS
from models.employee import Base, Employee
from db.session import get_sync_engine

LOCATION_COUNTS = [
    ("Mumbai",     75),
    ("Bangalore",  75),
    ("Delhi",      60),
    ("Hyderabad",  60),
    ("Chennai",    50),
    ("Pune",       40),
    ("Kolkata",    40),
    ("New York",   30),
    ("London",     25),
    ("Singapore",  25),
]

fake_in = Faker("en_IN")
fake_us = Faker("en_US")
fake_uk = Faker("en_GB")


def _faker_for(location: str) -> Faker:
    if location in ("New York",):
        return fake_us
    if location in ("London",):
        return fake_uk
    if location in ("Singapore",):
        return random.choice([fake_in, fake_us])  # type: ignore[return-value]
    return fake_in if random.random() < 0.8 else fake_us


def generate_employees() -> list[Employee]:
    rows: list[Employee] = []
    for location, count in LOCATION_COUNTS:
        for _ in range(count):
            fake = _faker_for(location)
            rows.append(
                Employee(
                    name=fake.name(),
                    age=random.randint(22, 65),
                    department=random.choice(DEPARTMENTS),
                    office_location=location,
                )
            )
    # Top up to exactly 500 with random Indian employees
    while len(rows) < 500:
        rows.append(
            Employee(
                name=fake_in.name(),
                age=random.randint(22, 65),
                department=random.choice(DEPARTMENTS),
                office_location=random.choice([loc for loc, _ in LOCATION_COUNTS]),
            )
        )
    return rows[:500]


def main() -> None:
    from config.settings import settings

    print(f"[PRISM] Seeding employee database at: {settings.database_url}")
    engine = get_sync_engine()
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        existing = session.query(Employee).count()
        if existing >= 500:
            print(f"[OK] Already seeded: {existing} rows -- skipping.")
            return

        session.query(Employee).delete()
        employees = generate_employees()
        session.add_all(employees)
        session.commit()

        total = session.query(Employee).count()
        assert total == 500, f"Expected 500, got {total}"

        print(f"[OK] Seeded {total} employee records\n")
        print(f"{'Location':<15} {'Count':>6}")
        print("-" * 23)
        from sqlalchemy import text
        rows = session.execute(
            text(
                "SELECT office_location, COUNT(*) as cnt "
                "FROM employees GROUP BY office_location ORDER BY cnt DESC"
            )
        ).fetchall()
        for loc, cnt in rows:
            print(f"{loc:<15} {cnt:>6}")


if __name__ == "__main__":
    main()
