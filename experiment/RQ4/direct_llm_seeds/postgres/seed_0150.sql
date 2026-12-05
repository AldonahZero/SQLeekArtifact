SELECT textout(textin((SELECT (ROW('deep', (SELECT 'inner'::text))::record)::text)));
