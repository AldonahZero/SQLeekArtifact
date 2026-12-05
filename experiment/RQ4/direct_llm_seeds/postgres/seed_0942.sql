CREATE TYPE comp12 AS (a int, b text); SELECT (SELECT (ROW(7,'seven')::comp12)::text);
