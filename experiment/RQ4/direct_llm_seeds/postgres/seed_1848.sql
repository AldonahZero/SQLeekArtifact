CREATE TYPE s_t AS (s text); SELECT textout(ROW((SELECT 'sub'::text))::s_t::text);
