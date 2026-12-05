SELECT (SELECT (ROW(1, 'sub'))::text FROM (SELECT 1) s);
