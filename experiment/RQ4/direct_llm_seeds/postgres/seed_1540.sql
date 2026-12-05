CREATE TYPE i_t AS (i inet); SELECT textout(ROW('192.168.0.1/24'::inet)::i_t::text);
