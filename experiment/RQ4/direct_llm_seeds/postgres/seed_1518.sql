CREATE TYPE my_comp AS (a int, b text); SELECT textout(ROW(1, 'x')::my_comp::text) UNION ALL SELECT textout(ROW(2, 'y')::my_comp::text);
