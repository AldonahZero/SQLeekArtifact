CREATE TYPE m_t AS (m money); SELECT textout(ROW(1234.56::money)::m_t::text);
