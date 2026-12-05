CREATE VIEW v2 AS SELECT ROW(2, 'view comp')::mycomp AS c; SELECT textout(textin(c::text)) FROM v2;
