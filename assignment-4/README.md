# Assignment 4 — Function-Based Employee Register (SQLite & pandas)

**Samaksh Gandhi — A1 B3 48**

## Objective

Develop a procedural (function-based) employee CRUD application combining parameterized SQLite transactions for mutations with `pandas` DataFrames for querying and formatted reporting.

## Implementation Highlights

- **Standalone CRUD Functions:** `records()`, `find()`, `create()`, `update()`, and `delete()` operate directly on a passed `sqlite3.Connection` without a wrapper class.
- **pandas Integration:** `records()` and `find()` execute `pandas.read_sql_query()` to return `DataFrame` objects; `display_dataframe()` derives the formatted `Salary (INR)` column using `Decimal` precision and renders tabular output via `DataFrame.to_string(index=False)`.
- **Safe Mutations:** All `INSERT`, `UPDATE`, and `DELETE` queries use bound parameters inside SQLite transactions.

## Setup & Execution

Install `pandas` first, then run the script:

```bat
py -m pip install -r requirements.txt
py main.py
```

## Example Walkthrough

| Action | Inputs | Expected Output |
|---|---|---|
| Add | `1`, `401`, `Kabir Mehta`, `Data Science`, `55000.00` | `Employee added.` |
| List All | `2` | DataFrame table showing `401  Kabir Mehta  Data Science  55000.00` |
| Update | `4`, `401`, `Kabir Mehta`, `MLOps`, `67250.75` | `Employee updated.` |
| Persistence Check | `0`, re-run `py main.py`, `3`, `401` | DataFrame table showing `401  Kabir Mehta  MLOps  67250.75` |
| Delete | `5`, `401`, `y` | `Employee deleted.` |
| Verify Removal | `3`, `401` | `Employee not found.` |
