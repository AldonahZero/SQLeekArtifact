CREATE TYPE s_t AS (s text); SELECT textout(ROW(repeat('x', 100))::s_t::text);
