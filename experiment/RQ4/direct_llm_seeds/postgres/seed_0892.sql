CREATE TYPE comp_l AS (a int, b text); SELECT textout((SELECT ROW(1, 'sub')::comp_l)::text);
