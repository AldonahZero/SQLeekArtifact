CREATE TYPE m_t AS (m int, n text); SELECT textout(ROW(1, 'one')::m_t::text) FROM (SELECT 1) s;
