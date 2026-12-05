CREATE TYPE comp_nested AS (inner_c mycomp, n int); CREATE TYPE mycomp AS (a int, b text); SELECT textout(ROW(ROW(1,'x')::mycomp, 2)::comp_nested::text);
