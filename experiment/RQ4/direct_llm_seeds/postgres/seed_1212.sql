CREATE TYPE comp_t AS (a int, b text); SELECT textout(ROW(1, 'x')::comp_t::text) WHERE EXISTS (SELECT 1);
