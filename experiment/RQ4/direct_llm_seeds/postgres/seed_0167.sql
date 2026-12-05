CREATE TYPE comp8 AS (a text, b text, c text); SELECT textout((ROW('x', 'y', 'z')::comp8)::text);
