# Assignment 3 — Class-Based Employee Register (SQLite)

**Samaksh Gandhi — A1 B3 48**

## Objective

Build a menu-driven employee CRUD system backed by a relational SQLite database (`employees.db`) managed through a dedicated repository class.

## Implementation Highlights

- **`EmployeeDatabase`:** Encapsulates a `sqlite3.Connection` (with context manager cleanup), initializes the `employee` table with `CHECK` constraints, and maps rows to `Employee` dataclass instances.
- **Transactional Safety:** Every write (`create`, `update`, `delete`) uses parameterized SQL statements inside `with self.db:` transaction blocks.
- **Aligned Table Output:** Formats query results into a padded console table with exact INR currency rendering from integer paise.

## Table Schema (`employee`)

| Column | Constraint / Type |
|---|---|
| `employee_id` | `INTEGER PRIMARY KEY CHECK (employee_id > 0)` |
| `name` | `TEXT NOT NULL CHECK (length(trim(name)) > 0)` |
| `department` | `TEXT NOT NULL CHECK (length(trim(department)) > 0)` |
| `salary_paise` | `INTEGER NOT NULL CHECK (salary_paise >= 0)` |

## Example Walkthrough

Run `py main.py` from this folder:

| Action | Inputs | Expected Output |
|---|---|---|
| Add | `1`, `301`, `Riya Verma`, `Product`, `48000.00` | `Employee added.` |
| List All | `2` | Table displaying `301 \| Riya Verma \| Product \| 48000.00` |
| Update | `4`, `301`, `Riya Verma`, `Senior Product`, `58500.25` | `Employee updated.` |
| Persistence Check | `0`, re-run `py main.py`, `3`, `301` | Table displaying `301 \| Riya Verma \| Senior Product \| 58500.25` |
| Delete | `5`, `301`, `y` | `Employee deleted.` |
| Verify Removal | `3`, `301` | `Employee not found.` |
