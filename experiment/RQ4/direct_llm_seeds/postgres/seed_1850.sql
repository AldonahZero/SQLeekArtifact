CREATE TYPE z_t AS (z text); SELECT textout(ROW('z')::z_t::text) UNION ALL SELECT textout(ROW('w')::z_t::text);
