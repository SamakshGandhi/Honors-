# Assignment 2 — Class-Based Employee Register (CSV Persistence)

**Samaksh Gandhi — A1 B3 48**

## Objective

Implement a menu-driven employee CRUD (Create, Read, Update, Delete) application using object-oriented Python and CSV storage.

## Implementation Highlights

- **`Employee` dataclass:** Represents each immutable employee entry (`employee_id`, `name`, `department`, `salary_paise`) and formats paise accurately to two-decimal INR.
- **`EmployeeCSV`:** Reads rows via `csv.DictReader` and persists changes by writing to a temporary staging file in the same directory before atomically replacing `employees.csv`.
- **Validation:** Enforces unique positive 64-bit integer IDs, non-empty names/departments, and exact decimal-to-paise salary conversion.

## Schema (`employees.csv`)

| Column | Description |
|---|---|
| `employee_id` | Unique positive integer identifier |
| `name` | Employee full name |
| `department` | Assigned department |
| `salary_paise` | Non-negative integer salary stored in paise (entered/displayed in INR) |

## Example Walkthrough

Run `py main.py` from this folder and test the full CRUD flow:

| Action | Inputs | Expected Output |
|---|---|---|
| Add | `1`, `201`, `Aarav Sharma`, `Engineering`, `52000.00` | `Employee added.` |
| List All | `2` | Table displaying `201 \| Aarav Sharma \| Engineering \| 52000.00` |
| Update | `4`, `201`, `Aarav Sharma`, `Platform`, `64500.50` | `Employee updated.` |
| Persistence Check | `0`, re-run `py main.py`, `3`, `201` | Table displaying `201 \| Aarav Sharma \| Platform \| 64500.50` |
| Delete | `5`, `201`, `y` | `Employee deleted.` |
| Verify Removal | `3`, `201` | `Employee not found.` |
