INSERT INTO departments (id, name) VALUES
  (1, 'Engineering'),
  (2, 'Sales'),
  (3, 'Support'),
  (4, 'Finance'),
  (5, 'Legal');
INSERT INTO employees (id, name, department_id, manager_id, salary, hire_date, title) VALUES
  (1, 'Bea Ochoa', 1, NULL, 105000, '2014-02-10', 'Director'),
  (2, 'Caleb Ruiz', 1, 1, 80000, '2018-05-21', 'Engineer'),
  (3, 'Dana Mejía', 1, 1, 80000, '2020-09-14', 'Engineer'),
  (4, 'Efraín Solís', 1, 2, 80000, '2022-03-07', 'Engineer'),
  (5, 'Flor Aguirre', 1, 3, 61000, '2024-01-15', 'Junior Engineer'),
  (6, 'Gael Montes', 2, NULL, 90000, '2013-11-04', 'Sales Director'),
  (7, 'Hilda Prado', 2, 6, 66000, '2019-06-03', 'Sales Rep'),
  (8, 'Iván Cota', 2, 6, 49000, '2023-02-27', 'Sales Rep'),
  (9, 'Julia Ferrer', 3, NULL, 70000, '2017-08-19', 'Support Lead'),
  (10, 'Kevin Lima', 3, 9, 45000, '2021-04-12', 'Agent'),
  (11, 'Laura Beltrán', 3, 9, 45000, '2022-10-24', 'Agent'),
  (12, 'Mateo Zúñiga', 4, NULL, 82000, '2016-12-01', 'Controller'),
  (13, 'Nelly Arce', 4, 12, 59000, '2018-01-02', 'Analyst');
