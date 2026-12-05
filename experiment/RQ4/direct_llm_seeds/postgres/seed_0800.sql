CREATE TYPE comp AS (id int, name text); CREATE VIEW comp_view AS SELECT ROW(id, name)::comp::text AS t FROM (VALUES (1,'a'),(2,'b')) v(id,name); SELECT textout(t) FROM comp_view;
