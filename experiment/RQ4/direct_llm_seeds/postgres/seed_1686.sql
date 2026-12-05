SELECT textout(('nested ' || (SELECT 'subquery'::text))::text);
