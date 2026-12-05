CREATE TYPE s_t AS (s text); CREATE VIEW v_s AS SELECT ROW('view')::s_t AS val; SELECT textout(val::text) FROM v_s;
