CREATE VIEW v1 AS SELECT 'view text'::text AS v; SELECT textout(textin(v)) FROM v1;
