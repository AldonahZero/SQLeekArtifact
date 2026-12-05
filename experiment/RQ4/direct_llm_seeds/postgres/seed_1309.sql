CREATE TYPE my_comp AS (a int, b text); SELECT (SELECT (ROW(1, 'abc'))::my_comp::text);
