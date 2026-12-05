CREATE TYPE t_t AS (t text); SELECT textout(t) FROM (SELECT ROW('nested')::t_t::text AS t) sub;
