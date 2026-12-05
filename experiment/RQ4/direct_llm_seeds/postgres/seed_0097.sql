CREATE TYPE r_t AS (r record); SELECT textout(ROW(ROW(1,'x'))::r_t::text);
