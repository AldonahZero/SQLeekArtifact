CREATE TYPE comp17 AS (a text); SELECT (ROW('with " quote')::comp17)::text;
