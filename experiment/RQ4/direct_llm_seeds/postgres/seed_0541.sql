CREATE TYPE t7 AS (u uuid, t text); SELECT textout(textin(ROW('123e4567-e89b-12d3-a456-426614174000'::uuid, 'uuid')::t7::text));
