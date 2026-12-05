CREATE TYPE x_t AS (x text); SELECT textout(x) FROM (SELECT ROW('nested')::x_t::text AS x) q;
