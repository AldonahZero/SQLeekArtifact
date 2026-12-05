CREATE TYPE mytype AS (a int, b text); CREATE VIEW v AS SELECT ROW(1, 'view')::mytype AS val; SELECT textout(val::text) FROM v;
