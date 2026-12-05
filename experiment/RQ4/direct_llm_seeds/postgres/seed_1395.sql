SELECT (SELECT (ROW(1, 'nested'))::text FROM generate_series(1,1));
