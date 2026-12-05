CREATE TYPE comp_all_null AS (a int, b text); SELECT textout(ROW(NULL, NULL)::comp_all_null::text);
