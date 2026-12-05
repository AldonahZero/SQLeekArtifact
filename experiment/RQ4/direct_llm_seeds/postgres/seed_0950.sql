CREATE TYPE comp20 AS (a text); SELECT (SELECT (SELECT (ROW('deep')::comp20)::text));
