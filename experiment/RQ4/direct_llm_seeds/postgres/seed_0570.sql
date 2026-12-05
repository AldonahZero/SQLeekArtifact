SELECT textout((SELECT ROW('nested', 99)::record::text)::text);
