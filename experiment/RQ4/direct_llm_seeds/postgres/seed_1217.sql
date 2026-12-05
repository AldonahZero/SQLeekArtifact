CREATE TYPE comp_t AS (a int, b text); SELECT textout(ROW(1, 'x')::comp_t::text) FROM (SELECT 1) s WHERE s.x = 2;
