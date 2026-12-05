CREATE TYPE jt AS (j jsonb); SELECT textout(ROW('{"k":"v"}'::jsonb)::jt::text);
