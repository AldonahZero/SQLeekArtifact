CREATE TYPE my_comp AS (a int, b text); SELECT textout(ROW(1, 'x')::my_comp::text) FROM (SELECT ROW(1, 'x')::my_comp AS c) AS s WHERE s.c IS NOT NULL;
