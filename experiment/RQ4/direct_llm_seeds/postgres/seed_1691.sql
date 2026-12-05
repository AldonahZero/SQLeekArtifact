CREATE TYPE comp AS (a int, b text); SELECT textout(ROW(3, 'three')::comp::text);
