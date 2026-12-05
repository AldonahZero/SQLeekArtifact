CREATE TYPE my_comp AS (a int, b text); SELECT textout(ROW(19, 'h')::my_comp::text) FROM (SELECT 1) a WHERE NOT EXISTS (SELECT 1 FROM (SELECT 1) b WHERE false);
