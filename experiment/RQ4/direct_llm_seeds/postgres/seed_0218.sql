CREATE TYPE comp AS (a int, b text); SELECT textout(ROW(1, NULL)::comp::text);
