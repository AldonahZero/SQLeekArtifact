CREATE TYPE r_t AS (r real, d double precision); SELECT textout(ROW(1.5::real, 2.25::double precision)::r_t::text);
