CREATE TYPE t11 AS (s text); CREATE VIEW v11 AS SELECT ROW('view value')::t11::text AS c; SELECT textout(textin(c)) FROM v11;
