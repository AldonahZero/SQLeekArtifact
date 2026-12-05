CREATE TYPE q_t AS (q text); SELECT textout(ROW('a"b''c')::q_t::text);
