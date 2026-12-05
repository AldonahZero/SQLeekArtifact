CREATE TYPE comp_with_null AS (a int, b text); SELECT textout(ROW(1, NULL)::comp_with_null::text);
