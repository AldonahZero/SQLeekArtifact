CREATE TYPE r_t AS (r text); SELECT textout(ROW(('x' || chr(13) || 'y'))::r_t::text);
