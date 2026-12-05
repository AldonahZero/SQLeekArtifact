CREATE TYPE comp15 AS (a text); SELECT (ROW('with ) paren')::comp15)::text;
