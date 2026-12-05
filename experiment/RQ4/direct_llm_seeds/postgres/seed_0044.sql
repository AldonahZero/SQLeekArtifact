CREATE TYPE my_comp AS (id int, name text); SELECT textout(ROW(1, 'frank')::my_comp::text);
