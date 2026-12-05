SELECT textout(('prefix-' || (ROW(9, 'mid')::record)::text || '-suffix')::text);
