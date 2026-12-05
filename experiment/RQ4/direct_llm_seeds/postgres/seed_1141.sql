CREATE TYPE my_comp AS (a int, b text); SELECT textout(ROW(11, 'p')::my_comp::text) OFFSET 0;
