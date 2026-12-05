CREATE TYPE my_comp AS (a int, b text); SELECT textout(ROW(10, 'q')::my_comp::text) LIMIT 1;
