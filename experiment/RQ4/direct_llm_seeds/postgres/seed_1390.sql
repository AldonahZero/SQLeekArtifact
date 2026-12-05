CREATE VIEW v_nested AS SELECT (SELECT (ROW(1, 'nested_view'))::text) AS t; SELECT t FROM v_nested;
