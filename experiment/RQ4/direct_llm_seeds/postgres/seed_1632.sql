CREATE TYPE comp2 AS (name text, tags text[]); SELECT textout(ROW('n', ARRAY['a','b'])::comp2::text::text);
