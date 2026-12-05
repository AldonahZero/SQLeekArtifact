CREATE VIEW v_comp AS SELECT (ROW(1, 'view_comp'))::text AS t; SELECT t, length(t) FROM v_comp;
