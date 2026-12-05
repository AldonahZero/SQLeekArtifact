CREATE VIEW comp_view AS SELECT ROW(1, 'view comp')::mycomp AS c; SELECT textout(c::text) FROM comp_view;
