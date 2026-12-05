CREATE TYPE b_t AS (b bytea); SELECT textout(ROW('\xdeadbeef'::bytea)::b_t::text);
