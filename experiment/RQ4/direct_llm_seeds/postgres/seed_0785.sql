CREATE TYPE ts_t AS (t timestamptz); SELECT textout(ROW('2020-01-02 03:04:05+00'::timestamptz)::ts_t::text);
