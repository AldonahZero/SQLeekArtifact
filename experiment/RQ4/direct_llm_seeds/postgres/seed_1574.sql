CREATE TYPE comp_view AS (v int); CREATE VIEW v_comp AS SELECT ROW(1)::comp_view AS c; SELECT textout(c::text) FROM v_comp;
