CREATE TYPE j_t AS (doc jsonb); SELECT textout(ROW('{"k":"v"}'::jsonb)::j_t::text);
