CREATE TYPE d_t AS (d date); SELECT textout(ROW('2021-12-31'::date)::d_t::text);
