CREATE TYPE m_t AS (m text); SELECT textout(ROW(repeat('x', 1000))::m_t::text);
