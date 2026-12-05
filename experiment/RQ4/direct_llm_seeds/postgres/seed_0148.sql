SELECT textout(textin((SELECT (ROW(1,'nested')::record)::text)));
