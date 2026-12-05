CREATE TYPE comp_q AS (a int, b text); SELECT ROW(1, 'a')::comp_q::text UNION ALL SELECT ROW(2, 'b')::comp_q::text;
