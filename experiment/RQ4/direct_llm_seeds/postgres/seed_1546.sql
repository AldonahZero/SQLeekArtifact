CREATE TYPE r_t AS (r int); SELECT textout(ROW(42)::r_t::text) FROM (SELECT 1) AS sub;
