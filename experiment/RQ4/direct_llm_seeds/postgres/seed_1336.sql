CREATE VIEW v_text AS SELECT (ROW(1, 'v')::record)::text AS t; SELECT textout(t) FROM v_text;
