CREATE TYPE comp12 AS (a text, b text); SELECT textout((SELECT ROW('inner', 'query')::comp12)::text);
