CREATE VIEW v_text AS SELECT (ROW(1, 'view'))::text AS t; SELECT t FROM v_text;
