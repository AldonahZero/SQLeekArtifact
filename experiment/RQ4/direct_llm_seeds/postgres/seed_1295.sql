CREATE TYPE comp AS (x int, y text); SELECT textout(textin(c::text)) FROM (VALUES (ROW(1,'a')::comp), (ROW(2,'b')::comp)) t(c);
