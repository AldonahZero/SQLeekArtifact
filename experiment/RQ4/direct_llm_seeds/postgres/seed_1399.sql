CREATE TYPE my_comp2 AS (a int, b text); SELECT (ROW(1, 'x'))::my_comp2::text;
