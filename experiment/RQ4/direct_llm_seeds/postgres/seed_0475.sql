SELECT textout(('nested: ' || (SELECT 'inner'::text))::text);
