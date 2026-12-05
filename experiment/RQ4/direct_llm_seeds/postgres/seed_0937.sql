CREATE TYPE comp7 AS (x text); SELECT (SELECT (ROW('nested')::comp7)::text);
