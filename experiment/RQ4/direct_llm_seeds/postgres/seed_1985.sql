CREATE TYPE bool_type AS (flag boolean); SELECT (ROW(true)::bool_type)::text;
