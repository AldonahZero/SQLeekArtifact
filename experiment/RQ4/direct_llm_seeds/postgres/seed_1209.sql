CREATE TYPE comp_t AS (a int, b text); CREATE VIEW v AS SELECT ROW(3, 'view')::comp_t AS c; SELECT textout(c::text) FROM v;
