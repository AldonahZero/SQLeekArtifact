CREATE TYPE comp2 AS (id int, name text, tags text[]); SELECT (ROW(42, 'widget', ARRAY['red','blue'])::comp2)::text;
