CREATE TYPE i_t AS (i interval); SELECT textout(ROW('1 day 02:03:04'::interval)::i_t::text);
