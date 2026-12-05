CREATE TYPE comp AS (a int, b text); SELECT textout(ROW(NULL, NULL)::comp::text);
