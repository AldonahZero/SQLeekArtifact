CREATE TYPE my_comp AS (id int, name text); SELECT textout(ROW(1, 'heidi')::my_comp::text) WHERE EXISTS (SELECT 1);
