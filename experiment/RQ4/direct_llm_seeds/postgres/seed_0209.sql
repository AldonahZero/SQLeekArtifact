CREATE TYPE comp AS (a int, b text); SELECT textout(ROW(1, 'has, comma')::comp::text);
