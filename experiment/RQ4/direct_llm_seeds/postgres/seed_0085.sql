CREATE TYPE ts_t AS (t timestamptz); SELECT textout(ROW('2020-01-01 00:00:00+00'::timestamptz)::ts_t::text);
