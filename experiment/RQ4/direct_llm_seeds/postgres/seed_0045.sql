CREATE TYPE my_comp AS (id int, name text); SELECT textout(ROW(1, 'grace')::my_comp::text) FROM generate_series(1,1);
