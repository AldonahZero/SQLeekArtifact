CREATE TYPE comp9 AS (a int, b text); SELECT textout(ROW(7, '')::comp9::text::text);
