CREATE TYPE my_comp AS (a int, b text); SELECT (ROW(1, 'abc'))::my_comp::text; SELECT (ROW(2, 'def'))::my_comp::text;
