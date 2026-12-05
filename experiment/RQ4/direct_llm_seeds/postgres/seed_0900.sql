CREATE TYPE comp_t AS (x text, y text); SELECT textout(ROW('first', 'second')::comp_t::text) WHERE EXISTS (SELECT 1);
