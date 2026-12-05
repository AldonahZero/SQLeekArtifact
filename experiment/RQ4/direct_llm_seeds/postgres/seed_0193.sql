CREATE TYPE w_t AS (w text); SELECT textout((SELECT ROW('sub')::w_t::text));
