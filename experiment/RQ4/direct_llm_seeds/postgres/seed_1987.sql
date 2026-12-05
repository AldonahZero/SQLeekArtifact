CREATE TYPE text_type AS (t text); SELECT (ROW('Hello, World!')::text_type)::text;
