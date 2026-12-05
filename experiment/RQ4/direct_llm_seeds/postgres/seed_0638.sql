CREATE VIEW v_text AS SELECT 'view text'::text AS t; SELECT textout(t) FROM v_text;
