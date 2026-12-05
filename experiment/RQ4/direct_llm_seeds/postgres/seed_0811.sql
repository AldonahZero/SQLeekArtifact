CREATE TYPE mycomposite AS (a int, b text, c timestamp); SELECT textout(ROW(1, 'hello', '2020-01-01 12:00:00')::mycomposite::text);
