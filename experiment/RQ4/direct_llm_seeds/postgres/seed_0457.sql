CREATE TYPE mytype AS (a int, b text); CREATE VIEW v AS SELECT ROW(3, 'z')::mytype AS val; SELECT textout(val::text) FROM v;
