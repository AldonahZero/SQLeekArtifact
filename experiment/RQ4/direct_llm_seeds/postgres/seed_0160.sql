CREATE TYPE comp7 AS (a int, b text); CREATE VIEW v7 AS SELECT (ROW(7, 'seven')::comp7)::text AS txt; SELECT textout(txt) FROM v7;
