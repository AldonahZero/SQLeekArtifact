CREATE TYPE comp2 AS (name text, tags text[]); SELECT (ROW('alice', ARRAY['a','b'])::comp2)::text;
