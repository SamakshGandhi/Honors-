# Advanced Python for Machine Learning — Honors Lab

**Student:** Samaksh Gandhi  
**Batch:** A1 B3  
**Roll No.:** 48  
**Course:** Advanced Python for Machine Learning (`25CS03HT0301`) — Semester III, Ramdeobaba University

---

## Lab Index

| # | Directory | Summary |
|---|---|---|
| 1 | [assignment-1/](assignment-1/) | Extensible multi-gateway payment engine built with Abstract Factory & Registry patterns |
| 2 | [assignment-2/](assignment-2/) | Class-based employee CRUD register using atomic CSV file persistence |
| 3 | [assignment-3/](assignment-3/) | Class-based employee CRUD register backed by transactional SQLite storage |
| 4 | [assignment-4/](assignment-4/) | Function-based employee CRUD register powered by SQLite and `pandas` DataFrames |

## Running Locally (Windows)

Execute any assignment from the repository root (Python 3.9+):

```bat
py assignment-1\main.py
py assignment-2\main.py
py assignment-3\main.py
```

For Assignment 4, install `pandas` before running:

```bat
py -m pip install -r assignment-4\requirements.txt
py assignment-4\main.py
```

> **Note:** Assignments 2–4 manage local data files (`employees.csv` or `employees.db`) inside their respective directories, which are ignored by Git via `.gitignore`. All sample credentials and employee records used in demonstrations are strictly fictional.
