CREATE TYPE p_t AS (p text); SELECT textout(ROW(('pre' || chr(9) || 'post'))::p_t::text);
