CREATE TYPE comp_uuid AS (u uuid); SELECT textout(ROW('123e4567-e89b-12d3-a456-426614174000'::uuid)::comp_uuid::text);
