CREATE TYPE comp9 AS (t text); CREATE VIEW v1 AS SELECT ROW('viewval')::comp9::text AS c; SELECT textout(textin(c)) FROM v1;
