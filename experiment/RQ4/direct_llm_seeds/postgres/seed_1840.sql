CREATE TYPE r_t AS (r int4range); SELECT textout(ROW('[1,10)'::int4range)::r_t::text);
