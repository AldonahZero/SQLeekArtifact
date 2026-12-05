SELECT textout((SELECT ROW(12, 'nested-sub')::record)::text);
