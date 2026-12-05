CREATE TYPE comp AS (x int, y text); SELECT textout(textin(ROW(1, 'one')::comp::text)) FROM (SELECT 1) s WHERE (SELECT count(*) FROM (SELECT 1) q) > 0;
