# Samaksh Gandhi — A1 B3 48
"""Class-based Employee CRUD register persisted safely to a CSV file."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import List, Optional, Tuple

MAX_ID = 2**63 - 1
MAX_SALARY_INR = Decimal("1000000000000")


@dataclass(frozen=True)
class Employee:
    """Immutable employee record with integer paise precision."""

    employee_id: int
    name: str
    department: str
    salary_paise: int

    @property
    def salary_inr(self) -> str:
        """Format stored paise as a two-decimal rupee string."""
        return f"{Decimal(self.salary_paise) / Decimal(100):.2f}"


class EmployeeCSV:
    """Manages employee records in a CSV file using atomic file replacement."""

    fields = ["employee_id", "name", "department", "salary_paise"]

    def __init__(self, path: Path) -> None:
        self.path = Path(path)
        if not self.path.exists():
            self.save([])

    def records(self) -> List[Employee]:
        """Load and validate all employee rows from CSV."""
        with self.path.open(encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            if reader.fieldnames != self.fields:
                raise ValueError("CSV header mismatch; expected employee schema.")
            employees = [
                Employee(
                    employee_id=int(row["employee_id"]),
                    name=row["name"],
                    department=row["department"],
                    salary_paise=int(row["salary_paise"]),
                )
                for row in reader
            ]
        return sorted(employees, key=lambda emp: emp.employee_id)

    def save(self, employees: List[Employee]) -> None:
        """Write CSV rows to a staging file and atomically replace the target CSV."""
        # Write completely and close temp file before replacing so partial writes never corrupt data.
        with NamedTemporaryFile(
            mode="w",
            dir=self.path.parent,
            delete=False,
            newline="",
            encoding="utf-8",
        ) as staging:
            staging_path = Path(staging.name)
            try:
                writer = csv.writer(staging)
                writer.writerow(self.fields)
                writer.writerows(
                    (emp.employee_id, emp.name, emp.department, emp.salary_paise)
                    for emp in employees
                )
            except BaseException:
                staging.close()
                staging_path.unlink(missing_ok=True)
                raise
        try:
            staging_path.replace(self.path)
        finally:
            staging_path.unlink(missing_ok=True)

    def find(self, employee_id: int) -> Optional[Employee]:
        """Return a matching Employee or None."""
        return next((emp for emp in self.records() if emp.employee_id == employee_id), None)

    def create(self, employee_id: int, name: str, department: str, salary_paise: int) -> None:
        """Insert a new employee record after verifying ID uniqueness."""
        employees = self.records()
        if any(emp.employee_id == employee_id for emp in employees):
            raise ValueError(f"Employee ID {employee_id} already exists.")
        employees.append(Employee(employee_id, name, department, salary_paise))
        self.save(employees)

    def update(self, employee_id: int, name: str, department: str, salary_paise: int) -> None:
        """Update an existing employee record by ID."""
        employees = self.records()
        for idx, emp in enumerate(employees):
            if emp.employee_id == employee_id:
                employees[idx] = Employee(employee_id, name, department, salary_paise)
                self.save(employees)
                return
        raise ValueError(f"Employee ID {employee_id} not found.")

    def delete(self, employee_id: int) -> None:
        """Remove an employee record by ID."""
        employees = self.records()
        remaining = [emp for emp in employees if emp.employee_id != employee_id]
        if len(remaining) == len(employees):
            raise ValueError(f"Employee ID {employee_id} not found.")
        self.save(remaining)


def prompt_employee_id() -> int:
    """Read and validate a positive 64-bit integer employee ID."""
    employee_id = int(input("Employee ID: ").strip())
    if not 1 <= employee_id <= MAX_ID:
        raise ValueError("Employee ID must be a positive 64-bit integer.")
    return employee_id


def prompt_employee_details() -> Tuple[str, str, int]:
    """Read and validate name, department, and salary in INR (converted to paise)."""
    name = input("Name: ").strip()
    department = input("Department: ").strip()
    if not name or not department:
        raise ValueError("Both name and department are required.")
    salary_inr = Decimal(input("Salary (INR): ").strip())
    if not salary_inr.is_finite() or not 0 <= salary_inr <= MAX_SALARY_INR or salary_inr != round(salary_inr, 2):
        raise ValueError("Salary must be between 0 and 1 trillion INR with up to 2 decimal places.")
    return name, department, int(salary_inr * 100)


def render_table(employees: List[Employee]) -> None:
    """Print employee records in an aligned text table."""
    if not employees:
        print("No employee records found.")
        return

    rows = [(str(e.employee_id), e.name, e.department, e.salary_inr) for e in employees]
    headers = ("ID", "Name", "Department", "Salary (INR)")
    widths = [max(len(headers[i]), *(len(r[i]) for r in rows)) for i in range(4)]

    fmt = f"{{:<{widths[0]}}} | {{:<{widths[1]}}} | {{:<{widths[2]}}} | {{:>{widths[3]}}}"
    print(fmt.format(*headers))
    print("-+-".join("-" * w for w in widths))
    for row in rows:
        print(fmt.format(*row))


def run_menu(store: EmployeeCSV) -> None:
    """Run the interactive CSV employee register menu."""
    print("=== Employee Register (CSV Storage) ===")
    while True:
        print("\n[1] Add  [2] List All  [3] Find  [4] Update  [5] Delete  [0] Exit")
        choice = input("Select option: ").strip()
        try:
            if choice == "0":
                print("Goodbye.")
                return
            if choice == "2":
                render_table(store.records())
                continue
            if choice not in {"1", "3", "4", "5"}:
                print("Invalid choice. Select 0-5.")
                continue

            emp_id = prompt_employee_id()
            existing = store.find(emp_id)

            if choice == "1":
                if existing is not None:
                    raise ValueError(f"Employee ID {emp_id} already exists.")
                store.create(emp_id, *prompt_employee_details())
                print("Employee added.")
            elif existing is None:
                print("Employee not found.")
            elif choice == "3":
                render_table([existing])
            elif choice == "4":
                store.update(emp_id, *prompt_employee_details())
                print("Employee updated.")
            else:
                confirm = input(f"Delete '{existing.name}' (ID {emp_id})? [y/N]: ").strip().lower()
                if confirm == "y":
                    store.delete(emp_id)
                    print("Employee deleted.")
                else:
                    print("Deletion cancelled.")
        except InvalidOperation:
            print("Invalid input: enter a numeric salary.")
        except (ValueError, OSError, csv.Error) as err:
            print(f"Error: {err}")


if __name__ == "__main__":
    try:
        run_menu(EmployeeCSV(Path(__file__).with_name("employees.csv")))
    except (EOFError, KeyboardInterrupt):
        print("\nSession closed.")
