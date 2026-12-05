CREATE TYPE n_t AS (n numeric); SELECT textout(ROW(123.456::numeric)::n_t::text);
