CREATE TYPE w_t AS (w text); CREATE VIEW v_w AS SELECT ROW('viewed'::text)::w_t AS val; SELECT textout(val::text) FROM v_w;
