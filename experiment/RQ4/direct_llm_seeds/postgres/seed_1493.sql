CREATE VIEW v1 AS SELECT 'view text'::text AS t; SELECT textout(textin(t)) FROM v1;
