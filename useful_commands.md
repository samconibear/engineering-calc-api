# Install packages:
```
pip install --trusted-host pypi.org --trusted-host files.pythonhosted.org --trusted-host pypi.python.org .
```

# Start the web server:
```
uvicorn main:app --host 0.0.0.0 --reload
```

# Sample SQL

## Initialise the database tables
```
CREATE TABLE IF NOT EXISTS results (
  calculation TEXT,
  run_name TEXT,
  inputs TEXT,
  result TEXT,
  created_at TEXT DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (calculation, run_name)
)
```

## Store a calculation
```
INSERT OR REPLACE INTO results (calculation, run_name, inputs, result) VALUES (?, ?, ?, ?)
```

## Get a calculation run
```
SELECT inputs, result, created_at FROM results WHERE calculation = ? AND run_name = ?
```

## list all the stored runs of a particular calculation
```
SELECT run_name, inputs, created_at FROM results WHERE calculation = ? ORDER BY created_at DESC
```

## Rename a calculation run 
```
UPDATE results SET run_name = ? WHERE calculation = ? AND run_name = ?
```