SELECT textout((SELECT ROW(1, 'inner')::record::text));
