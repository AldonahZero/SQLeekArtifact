CREATE TYPE comp_l AS (t text, ts timestamptz); SELECT textout(ROW('time', TIMESTAMPTZ '2024-01-01 00:00:00+00')::comp_l::text);
