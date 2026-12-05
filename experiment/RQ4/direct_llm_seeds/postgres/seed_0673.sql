CREATE TYPE comp_w AS (a int, b text); SELECT ROW(1, 'a')::comp_w::text = ROW(1, 'a')::comp_w::text;
