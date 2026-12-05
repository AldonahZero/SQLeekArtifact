CREATE TYPE i_t AS (i interval); SELECT textout(ROW('1 day 2 hours'::interval)::i_t::text);
