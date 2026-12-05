SELECT textout((SELECT ROW(2, 'nested subquery')::record::text)::text);
