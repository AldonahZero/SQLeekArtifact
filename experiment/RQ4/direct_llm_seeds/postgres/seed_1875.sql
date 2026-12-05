SELECT textout((SELECT c::text FROM (SELECT ROW(1, 'nested')::mycomp AS c) AS sub));
