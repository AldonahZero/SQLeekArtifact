CREATE TYPE a_t AS (a int); CREATE VIEW v_a AS SELECT ROW(1)::a_t AS r; SELECT textout(r::text) FROM v_a;
