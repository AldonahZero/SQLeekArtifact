CREATE TYPE comp_g AS (u uuid, m text); SELECT ROW('123e4567-e89b-12d3-a456-426614174000'::uuid, 'uuid')::comp_g::text;
