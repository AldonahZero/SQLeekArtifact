CREATE TYPE t_t AS (t text); SELECT textout(ROW('a' || chr(10) || 'b')::t_t::text) FROM (SELECT 1) AS x;
