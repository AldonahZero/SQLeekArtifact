CREATE TYPE comp18 AS (a text); SELECT (ROW(E'with\nnewline')::comp18)::text;
