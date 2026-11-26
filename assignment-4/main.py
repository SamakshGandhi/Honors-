# Samaksh Gandhi — A1 B3 48
"""Function-based Employee CRUD register using SQLite transactions and pandas DataFrames."""

from __future__ import annotations

from contextlib import closing
from decimal import Decimal, InvalidOperation
from pathlib import Path
import sqlite3
from typing import Tuple

import pandas as pd

MAX_ID = 2**63 - 1
MAX_SALARY_INR = Decimal("1000000000000")


def init_schema(conn: sqlite3.Connection) -> None:
    """Create the employee table if it does not already exist."""
    with conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS employee (
                employee_id INTEGER PRIMARY KEY CHECK (employee_id > 0),
                name TEXT NOT NULL CHECK (length(trim(name)) > 0),
                department TEXT NOT NULL CHECK (length(trim(department)) > 0),
                salary_paise INTEGER NOT NULL CHECK (salary_paise >= 0)
            )
            """
        )


def records(conn: sqlite3.Connection) -> pd.DataFrame:
    """Query all employees into a pandas DataFrame ordered by ID."""
    return pd.read_sql_query(
        "SELECT employee_id, name, department, salary_paise FROM employee ORDER BY employee_id",
        conn,
    )


def find(conn: sqlite3.Connection, employee_id: int) -> pd.DataFrame:
    """Query a single employee into a pandas DataFrame by primary key."""
    return pd.read_sql_query(
        "SELECT employee_id, name, department, salary_paise FROM employee WHERE employee_id = ?",
        conn,
        params=(employee_id,),
    )


def create(
    conn: sqlite3.Connection, employee_id: int, name: str, department: str, salary_paise: int
) -> None:
    """Insert a new employee row inside a SQLite transaction."""
    with conn:
        conn.execute(
            "INSERT INTO employee (employee_id, name, department, salary_paise) VALUES (?, ?, ?, ?)",
            (employee_id, name, department, salary_paise),
        )


def update(
    conn: sqlite3.Connection, employee_id: int, name: str, department: str, salary_paise: int
) -> None:
    """Update an existing employee row inside a SQLite transaction."""
    with conn:
        cursor = conn.execute(
            "UPDATE employee SET name = ?, department = ?, salary_paise = ? WHERE employee_id = ?",
            (name, department, salary_paise, employee_id),
        )
        if cursor.rowcount == 0:
            raise ValueError(f"Employee ID {employee_id} not found.")


def delete(conn: sqlite3.Connection, employee_id: int) -> None:
    """Delete an employee row by ID inside a SQLite transaction."""
    with conn:
        cursor = conn.execute("DELETE FROM employee WHERE employee_id = ?", (employee_id,))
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


def display_dataframe(frame: pd.DataFrame) -> None:
    """Format a pandas employee DataFrame with INR salary and print it."""
    if frame.empty:
        print("No employee records found.")
        return

    view = frame.copy()
    view["Salary (INR)"] = view["salary_paise"].map(
        lambda paise: f"{Decimal(int(paise)) / Decimal(100):.2f}"
    )
    view = view.rename(
        columns={
            "employee_id": "ID",
            "name": "Name",
            "department": "Department",
        }
    )[["ID", "Name", "Department", "Salary (INR)"]]
    print(view.to_string(index=False))


def run_menu(conn: sqlite3.Connection) -> None:
    """Run the interactive SQLite + pandas employee register menu."""
    print("=== Employee Register (SQLite + pandas) ===")
    while True:
        print("\n[1] Add  [2] List All  [3] Find  [4] Update  [5] Delete  [0] Exit")
        choice = input("Select option: ").strip()
        try:
            if choice == "0":
                print("Goodbye.")
                return
            if choice == "2":
                display_dataframe(records(conn))
                continue
            if choice not in {"1", "3", "4", "5"}:
                print("Invalid choice. Select 0-5.")
                continue

            emp_id = prompt_employee_id()
            matched = find(conn, emp_id)

            if choice == "1":
                if not matched.empty:
                    raise ValueError(f"Employee ID {emp_id} already exists.")
                create(conn, emp_id, *prompt_employee_details())
                print("Employee added.")
            elif matched.empty:
                print("Employee not found.")
            elif choice == "3":
                display_dataframe(matched)
            elif choice == "4":
                update(conn, emp_id, *prompt_employee_details())
                print("Employee updated.")
            else:
                emp_name = str(matched.iloc[0]["name"])
                confirm = input(f"Delete '{emp_name}' (ID {emp_id})? [y/N]: ").strip().lower()
                if confirm == "y":
                    delete(conn, emp_id)
                    print("Employee deleted.")
                else:
                    print("Deletion cancelled.")
        except InvalidOperation:
            print("Invalid input: enter a numeric salary.")
        except (ValueError, sqlite3.Error, pd.errors.DatabaseError) as err:
            print(f"Error: {err}")


if __name__ == "__main__":
    try:
        with closing(sqlite3.connect(Path(__file__).with_name("employees.db"))) as connection:
            init_schema(connection)
            run_menu(connection)
    except (EOFError, KeyboardInterrupt):
        print("\nSession closed.")
