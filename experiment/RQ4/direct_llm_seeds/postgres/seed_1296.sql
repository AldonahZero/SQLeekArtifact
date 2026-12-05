CREATE TYPE comp AS (x int, y text); SELECT textout(textin(ROW(1, 'one')::comp::text)) WHERE EXISTS (SELECT 1);
