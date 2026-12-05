CREATE TYPE my_comp AS (a int, b text); SELECT textout(ROW(7, 't')::my_comp::text) UNION ALL SELECT textout(ROW(8, 's')::my_comp::text);
