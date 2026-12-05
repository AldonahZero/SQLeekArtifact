CREATE TYPE comp AS (x int, y text); SELECT textout(textin(ROW(1, 'one')::comp::text)) FROM (SELECT ROW(1, 'one')::comp AS c) s WHERE s.c IS NOT NULL;
