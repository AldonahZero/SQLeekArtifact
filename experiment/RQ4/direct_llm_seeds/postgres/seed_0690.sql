CREATE TYPE comp_i AS (u uuid, t text); SELECT textout(ROW('00000000-0000-0000-0000-000000000000'::uuid, 'uuid')::comp_i::text);
