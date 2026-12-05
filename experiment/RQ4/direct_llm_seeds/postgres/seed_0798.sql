CREATE TYPE range_t AS (r int4range); SELECT textout(ROW('[1,10)'::int4range)::range_t::text);
