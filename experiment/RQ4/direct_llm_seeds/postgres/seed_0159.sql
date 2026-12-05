CREATE TYPE comp6 AS (v text); SELECT (SELECT (ROW('nested')::comp6)::text);
