CREATE TYPE comp5 AS (b bool, u uuid); SELECT textout(ROW(true, '00000000-0000-0000-0000-000000000001'::uuid)::comp5::text);
