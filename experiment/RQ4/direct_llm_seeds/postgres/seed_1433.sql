CREATE TYPE comp AS (a int, b text); SELECT textout(text (ROW(NULL, NULL)::comp)::text);
