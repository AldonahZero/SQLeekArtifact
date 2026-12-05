CREATE TYPE my_comp AS (id int, name text, active boolean); SELECT textout(ROW(1, 'alice', true)::my_comp::text);
