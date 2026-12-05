SELECT (SELECT (ROW(1, 'nested')::record)::text) AS t;
