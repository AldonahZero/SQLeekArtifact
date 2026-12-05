CREATE TYPE my_comp AS (a int, b text, c boolean); SELECT (ROW(1, 'abc', true))::my_comp::text;
