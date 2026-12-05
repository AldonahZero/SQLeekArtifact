CREATE TYPE q_t AS (q text); SELECT textout(ROW('it''s')::q_t::text);
