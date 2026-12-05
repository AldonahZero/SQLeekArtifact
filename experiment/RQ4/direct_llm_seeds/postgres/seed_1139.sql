CREATE TYPE my_comp AS (a int, b text); SELECT textout(ROW(9, 'r')::my_comp::text) ORDER BY 1;
