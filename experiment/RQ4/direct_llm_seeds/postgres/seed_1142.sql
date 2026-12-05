CREATE TYPE my_comp AS (a int, b text); SELECT textout(ROW(12, 'o')::my_comp::text) FROM generate_series(1,1);
