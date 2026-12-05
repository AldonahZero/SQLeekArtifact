SELECT (SELECT (ROW(9, 'inner')::record)::text FROM (SELECT 1) AS dummy) AS result;
