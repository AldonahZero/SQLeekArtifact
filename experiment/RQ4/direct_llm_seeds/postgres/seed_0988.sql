CREATE TYPE comp_null AS (a int, b text); SELECT textout(ROW(NULL, NULL)::comp_null::text);
