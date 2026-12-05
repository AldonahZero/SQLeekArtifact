SELECT textout((SELECT ROW(99, 'subquery')::record::text)::text);
