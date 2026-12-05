CREATE TYPE comp11 AS (a text, b int); SELECT textout((SELECT ROW('sub', 11)::comp11)::text);
