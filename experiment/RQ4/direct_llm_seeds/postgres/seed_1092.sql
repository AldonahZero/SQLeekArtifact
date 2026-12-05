CREATE TYPE comp_l AS (a int, b text); SELECT textout(ROW(1, 'a')::comp_l::text) UNION ALL SELECT textout(ROW(2, 'b')::comp_l::text);
