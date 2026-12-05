CREATE TYPE mytype AS (a int, b text); SELECT textout((SELECT ROW(2, 'y')::mytype)::text);
