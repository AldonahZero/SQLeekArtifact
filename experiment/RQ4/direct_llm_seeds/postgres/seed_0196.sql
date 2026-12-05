CREATE TYPE z_t AS (z text); SELECT textout(ROW('a' || chr(10) || 'b')::z_t::text);
