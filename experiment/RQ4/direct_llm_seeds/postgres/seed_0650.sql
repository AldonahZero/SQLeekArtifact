CREATE VIEW v_nested AS SELECT (SELECT 'deep'::text) AS d; SELECT textout(d) FROM v_nested;
