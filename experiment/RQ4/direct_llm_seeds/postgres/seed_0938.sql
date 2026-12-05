CREATE TYPE comp8 AS (a text, b text); SELECT (ROW('one','two')::comp8)::text;
