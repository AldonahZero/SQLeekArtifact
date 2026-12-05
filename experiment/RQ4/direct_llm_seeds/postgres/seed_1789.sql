CREATE TYPE comp9 AS (a text, b text); SELECT textout(textin(ROW('a,b', 'c"d')::comp9::text));
