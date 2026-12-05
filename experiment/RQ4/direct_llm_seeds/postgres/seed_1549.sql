CREATE TYPE p_t AS (p text); SELECT textout(ROW(t)::p_t::text) FROM (VALUES ('alpha'), ('beta')) AS x(t);
