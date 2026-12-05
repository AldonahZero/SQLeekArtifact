CREATE TYPE my_comp AS (a int, b text, c boolean); SELECT (ROW(42, 'nested', false))::my_comp::text;
