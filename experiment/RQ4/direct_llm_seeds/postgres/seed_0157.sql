CREATE TYPE comp4 AS (a text, b text); SELECT (ROW('foo', 'bar')::comp4)::text;
