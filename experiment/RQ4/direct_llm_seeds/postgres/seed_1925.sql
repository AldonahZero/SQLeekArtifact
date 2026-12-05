SELECT textout((SELECT textout(ROW(1, 'nested')::record::text)));
