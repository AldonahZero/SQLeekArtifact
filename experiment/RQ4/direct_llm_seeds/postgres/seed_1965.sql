CREATE TYPE comp10 AS (b boolean, u uuid); SELECT textout(ROW(true, '00000000-0000-0000-0000-000000000000'::uuid)::comp10::text);
