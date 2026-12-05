SELECT textout(textin((SELECT ROW(1, 'sub')::mycomp::text FROM (SELECT 1) s)));
