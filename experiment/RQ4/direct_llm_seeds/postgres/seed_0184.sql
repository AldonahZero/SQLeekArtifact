CREATE TYPE j_t AS (j jsonb); SELECT textout(ROW('{"k":1}'::jsonb)::j_t::text);
