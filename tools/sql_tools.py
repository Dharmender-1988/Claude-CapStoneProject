"""
SQL tools for the SQLAgent.
ORM-only contract: zero raw SQL strings ever constructed here.
"""

from __future__ import annotations

from agents import RunContextWrapper, function_tool
from sqlalchemy.orm import Session

from db.session import get_db_session
from models.contracts import (
    EmployeeFilter,
    EmployeeQueryResult,
    EmployeeRecord,
    NexusContext,
)
from models.employee import Employee
from utils.location import normalise_location


def _to_record(emp: Employee) -> EmployeeRecord:
    return EmployeeRecord(
        employee_id=emp.employee_id,
        name=emp.name,
        age=emp.age,
        department=emp.department,
        office_location=emp.office_location,
    )


def _build_result(emps: list[Employee], query_description: str) -> EmployeeQueryResult:
    return EmployeeQueryResult(
        employees=[_to_record(e) for e in emps],
        total_found=len(emps),
        query_description=query_description,
    )


@function_tool
def query_employees(
    ctx: RunContextWrapper[NexusContext],
    filters: EmployeeFilter,
) -> EmployeeQueryResult:
    """
    Query employees by any combination of name (partial, case-insensitive),
    department, office_location, age_min, age_max, or employee_id.
    Returns matching employee records.
    """
    session: Session = get_db_session()
    try:
        q = session.query(Employee)
        parts: list[str] = []

        if filters.employee_id is not None:
            q = q.filter(Employee.employee_id == filters.employee_id)
            parts.append(f"id={filters.employee_id}")

        if filters.name:
            q = q.filter(Employee.name.ilike(f"%{filters.name}%"))
            parts.append(f"name~{filters.name!r}")

        if filters.department:
            q = q.filter(Employee.department.ilike(f"%{filters.department}%"))
            parts.append(f"dept~{filters.department!r}")

        if filters.office_location:
            canonical = normalise_location(filters.office_location)
            q = q.filter(Employee.office_location == canonical)
            parts.append(f"loc={canonical!r}")

        if filters.age_min is not None:
            q = q.filter(Employee.age >= filters.age_min)
            parts.append(f"age>={filters.age_min}")

        if filters.age_max is not None:
            q = q.filter(Employee.age <= filters.age_max)
            parts.append(f"age<={filters.age_max}")

        emps = q.all()
        desc = "Filters: " + (", ".join(parts) if parts else "none (all employees)")
        result = _build_result(emps, desc)

        # Update NexusContext
        if ctx.context:
            ctx.context.last_employee_result = result
        return result
    finally:
        session.close()


@function_tool
def get_employees_by_location(
    ctx: RunContextWrapper[NexusContext],
    location: str,
) -> EmployeeQueryResult:
    """
    Return all employees whose office_location matches the given location.
    Applies canonical location normalisation before querying.
    """
    canonical = normalise_location(location)
    session: Session = get_db_session()
    try:
        emps = (
            session.query(Employee)
            .filter(Employee.office_location == canonical)
            .all()
        )
        result = _build_result(emps, f"All employees in {canonical!r}")
        if ctx.context:
            ctx.context.last_employee_result = result
            ctx.context.last_weather_location = canonical
        return result
    finally:
        session.close()


@function_tool
def get_employee_by_name(
    ctx: RunContextWrapper[NexusContext],
    name: str,
) -> EmployeeQueryResult:
    """
    Return employee record(s) matching the given name.
    Case-insensitive, partial match supported.
    """
    session: Session = get_db_session()
    try:
        emps = (
            session.query(Employee)
            .filter(Employee.name.ilike(f"%{name}%"))
            .all()
        )
        result = _build_result(emps, f"Name search: {name!r}")
        if ctx.context:
            ctx.context.last_employee_result = result
        return result
    finally:
        session.close()
