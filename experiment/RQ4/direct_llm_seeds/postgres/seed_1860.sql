CREATE VIEW text_view AS SELECT 'view text'::text AS val; SELECT textout(val) FROM text_view;
