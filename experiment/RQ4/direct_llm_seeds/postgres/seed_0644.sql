SELECT textout(('nested ' || (SELECT 'query'::text))::text);
