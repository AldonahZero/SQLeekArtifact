CREATE VIEW v_text AS SELECT ROW(1, 'view row')::record::text AS t; SELECT textout(t::text) FROM v_text;
