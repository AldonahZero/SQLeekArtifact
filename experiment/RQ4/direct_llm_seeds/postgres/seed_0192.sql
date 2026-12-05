CREATE TYPE v_t AS (v text); CREATE VIEW vv AS SELECT ROW('viewval')::v_t AS r; SELECT textout(r::text) FROM vv;
