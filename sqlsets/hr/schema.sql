CREATE TABLE departments (
  id INTEGER PRIMARY KEY,
  name VARCHAR(40) NOT NULL
);
CREATE TABLE employees (
  id INTEGER PRIMARY KEY,
  name VARCHAR(60) NOT NULL,
  department_id INTEGER NOT NULL,
  manager_id INTEGER,
  salary INTEGER NOT NULL,
  hire_date DATE NOT NULL,
  title VARCHAR(40) NOT NULL
);
