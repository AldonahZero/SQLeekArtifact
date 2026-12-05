CREATE TYPE comp AS (a int, b text); SELECT textout(ROW(13, 'thirteen')::comp::text);
