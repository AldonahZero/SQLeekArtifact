CREATE TYPE comp AS (x int, y text); SELECT textout(textin(ROW(1, 'one')::comp::text)) UNION ALL SELECT textout(textin(ROW(2, 'two')::comp::text));
