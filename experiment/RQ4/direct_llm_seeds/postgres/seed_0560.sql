SELECT textout((SELECT ROW(1, 'subquery')::record::text)::text);
