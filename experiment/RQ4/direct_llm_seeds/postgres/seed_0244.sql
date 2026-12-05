CREATE TYPE comp9 AS (a int, b text, c int); SELECT textout(ROW(1, 'mid', 3)::comp9::text);
