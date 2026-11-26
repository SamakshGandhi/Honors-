# Samaksh Gandhi — A1 B3 48
"""Class-based Employee CRUD register backed by SQLite transactions."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from pathlib import Path
import sqlite3
from typing import List, Optional, Tuple, Union

MAX_ID = 2**63 - 1
MAX_SALARY_INR = Decimal("1000000000000")


@dataclass(frozen=True)
class Employee:
    """Represents a row from the SQLite employee table."""

    employee_id: int
    name: str
    department: str
    salary_paise: int

    @property
    def salary_inr(self) -> str:
        return f"{Decimal(self.salary_paise) / Decimal(100):.2f}"


class EmployeeDatabase:
    """Owns a SQLite connection and provides transactional employee CRUD operations."""

    def __init__(self, source: Union[Path, str, sqlite3.Connection]) -> None:
        if isinstance(source, sqlite3.Connection):
            self.db = source
            self._owns_connection = False
        else:
            self.db = sqlite3.connect(source)
            self._owns_connection = True

        self.db.row_factory = sqlite3.Row
        with self.db:
            self.db.execute(
                """
                CREATE TABLE IF NOT EXISTS employee (
                    employee_id INTEGER PRIMARY KEY CHECK (employee_id > 0),
                    name TEXT NOT NULL CHECK (length(trim(name)) > 0),
                    department TEXT NOT NULL CHECK (length(trim(department)) > 0),
                    salary_paise INTEGER NOT NULL CHECK (salary_paise >= 0)
                )
                """
            )

    def __enter__(self) -> "EmployeeDatabase":
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.close()

    def close(self) -> None:
        """Close the SQLite connection if owned by this instance."""
        if self._owns_connection:
            self.db.close()

    @staticmethod
    def _to_employee(row: sqlite3.Row) -> Employee:
        return Employee(
            employee_id=row["employee_id"],
            name=row["name"],
            department=row["department"],
            salary_paise=row["salary_paise"],
        )

    def records(self) -> List[Employee]:
        """Return all employees ordered by employee_id."""
        rows = self.db.execute(
            "SELECT employee_id, name, department, salary_paise FROM employee ORDER BY employee_id"
        ).fetchall()
        return [self._to_employee(row) for row in rows]

    def find(self, employee_id: int) -> Optional[Employee]:
        """Fetch a single employee by primary key, or None if missing."""
        row = self.db.execute(
            "SELECT employee_id, name, department, salary_paise FROM employee WHERE employee_id = ?",
            (employee_id,),
        ).fetchone()
        return self._to_employee(row) if row is not None else None

    def create(self, employee_id: int, name: str, department: str, salary_paise: int) -> None:
        """Insert a new employee inside a SQLite transaction."""
        with self.db:
            self.db.execute(
                "INSERT INTO employee (employee_id, name, department, salary_paise) VALUES (?, ?, ?, ?)",
                (employee_id, name, department, salary_paise),
            )

    def update(self, employee_id: int, name: str, department: str, salary_paise: int) -> None:
        """Update an existing employee inside a SQLite transaction."""
        with self.db:
            cursor = self.db.execute(
                "UPDATE employee SET name = ?, department = ?, salary_paise = ? WHERE employee_id = ?",
                (name, department, salary_paise, employee_id),
            )
            if cursor.rowcount == 0:
                raise ValueError(f"Employee ID {employee_id} not found.")

    def delete(self, employee_id: int) -> None:
        """Delete an employee by primary key inside a SQLite transaction."""
        with self.db:
            cursor = self.db.execute(
                "DELETE FROM employee WHERE employee_id = ?",
                (employee_id,),
            )
            if cursor.rowcount == 0:
                raise ValueError(f"Employee ID {employee_id} not found.")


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
    """Display employee records in an aligned console table."""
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


def run_menu(repo: EmployeeDatabase) -> None:
    """Run the interactive SQLite employee register menu."""
    print("=== Employee Register (SQLite Storage) ===")
    while True:
        print("\n[1] Add  [2] List All  [3] Find  [4] Update  [5] Delete  [0] Exit")
        choice = input("Select option: ").strip()
        try:
            if choice == "0":
                print("Goodbye.")
                return
            if choice == "2":
                render_table(repo.records())
                continue
            if choice not in {"1", "3", "4", "5"}:
                print("Invalid choice. Select 0-5.")
                continue

            emp_id = prompt_employee_id()
            existing = repo.find(emp_id)

            if choice == "1":
                if existing is not None:
                    raise ValueError(f"Employee ID {emp_id} already exists.")
                repo.create(emp_id, *prompt_employee_details())
                print("Employee added.")
            elif existing is None:
                print("Employee not found.")
            elif choice == "3":
                render_table([existing])
            elif choice == "4":
                repo.update(emp_id, *prompt_employee_details())
                print("Employee updated.")
            else:
                confirm = input(f"Delete '{existing.name}' (ID {emp_id})? [y/N]: ").strip().lower()
                if confirm == "y":
                    repo.delete(emp_id)
                    print("Employee deleted.")
                else:
                    print("Deletion cancelled.")
        except InvalidOperation:
            print("Invalid input: enter a numeric salary.")
        except (ValueError, sqlite3.Error) as err:
            print(f"Error: {err}")


if __name__ == "__main__":
    try:
        with EmployeeDatabase(Path(__file__).with_name("employees.db")) as database:
            run_menu(database)
    except (EOFError, KeyboardInterrupt):
        print("\nSession closed.")
