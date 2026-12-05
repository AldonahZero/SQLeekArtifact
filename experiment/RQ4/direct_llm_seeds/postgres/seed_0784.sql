CREATE TYPE jt AS (doc jsonb); SELECT textout(ROW('{"k": [1,2]}'::jsonb)::jt::text);
