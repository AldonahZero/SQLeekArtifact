CREATE TYPE s_t AS (s text); SELECT textout(ROW(('emoji ' || chr(128512)))::s_t::text);
