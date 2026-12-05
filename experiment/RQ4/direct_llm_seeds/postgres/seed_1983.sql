CREATE TYPE uuid_type AS (id uuid); SELECT (ROW('123e4567-e89b-12d3-a456-426614174000'::uuid)::uuid_type)::text;
