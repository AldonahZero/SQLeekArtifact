CREATE TYPE j_t AS (doc jsonb); SELECT textout(ROW('{"k": [1,2,3]}'::jsonb)::j_t::text);
