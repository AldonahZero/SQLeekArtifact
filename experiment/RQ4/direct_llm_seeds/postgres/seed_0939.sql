CREATE TYPE comp9 AS (arr text[]); SELECT (ROW(ARRAY['p','q'])::comp9)::text;
