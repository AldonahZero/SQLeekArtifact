CREATE TYPE z_t AS (z int); SELECT textout((SELECT ROW(7)::z_t::text));
