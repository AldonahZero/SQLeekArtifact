CREATE TYPE m_t AS (m money); SELECT textout(ROW(12.34::money)::m_t::text);
