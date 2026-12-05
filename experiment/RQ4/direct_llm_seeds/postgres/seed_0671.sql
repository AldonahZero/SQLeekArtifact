CREATE TYPE comp_u AS (a int, b text); SELECT length(ROW(1, 'len')::comp_u::text);
