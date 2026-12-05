SELECT (SELECT (ROW(1, 'a')::record)::text FROM (SELECT 1) AS s) AS t;
