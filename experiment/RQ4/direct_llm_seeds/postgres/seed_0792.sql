CREATE TYPE c_t AS (c char(5)); SELECT textout(ROW('ab'::char(5))::c_t::text);
