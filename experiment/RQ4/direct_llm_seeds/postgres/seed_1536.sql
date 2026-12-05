CREATE TYPE t_t AS (ts timestamptz); SELECT textout(ROW('2020-01-02 03:04:05+00'::timestamptz)::t_t::text);
