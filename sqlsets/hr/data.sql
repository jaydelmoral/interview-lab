INSERT INTO departments (id, name) VALUES
  (1, 'Engineering'),
  (2, 'Sales'),
  (3, 'Support'),
  (4, 'Finance'),
  (5, 'Legal');
INSERT INTO employees (id, name, department_id, manager_id, salary, hire_date, title) VALUES
  (1, 'Paula Rivas', 1, NULL, 98000, '2016-03-01', 'Director'),
  (2, 'Quique Salas', 1, 1, 72000, '2019-07-15', 'Engineer'),
  (3, 'Rosa Bello', 1, 1, 72000, '2021-02-01', 'Engineer'),
  (4, 'Sergio Mora', 1, 2, 54000, '2023-05-10', 'Junior Engineer'),
  (5, 'Tania Lugo', 2, NULL, 85000, '2017-09-12', 'Sales Director'),
  (6, 'Ulises Pino', 2, 5, 51000, '2022-01-17', 'Sales Rep'),
  (7, 'Vera Cano', 2, 5, 58000, '2020-10-05', 'Sales Rep'),
  (8, 'Waldo Rey', 3, NULL, 64000, '2018-04-23', 'Support Lead'),
  (9, 'Ximena Gil', 3, 8, 39000, '2023-08-01', 'Agent'),
  (10, 'Yair Tello', 3, 8, 41000, '2021-11-29', 'Agent'),
  (11, 'Zoe Marín', 4, NULL, 77000, '2015-06-18', 'Controller'),
  (12, 'Abel Fonseca', 4, 11, 52000, '2024-02-12', 'Analyst');
