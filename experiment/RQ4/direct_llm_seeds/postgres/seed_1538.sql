CREATE TYPE n_t AS (n numeric); SELECT textout(ROW(12345.6789::numeric)::n_t::text);
