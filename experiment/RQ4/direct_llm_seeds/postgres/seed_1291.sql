CREATE TYPE comp AS (x int, y text); SELECT textout(textin(c::text)) FROM (SELECT ROW(7, 'seven')::comp AS c) sub;
