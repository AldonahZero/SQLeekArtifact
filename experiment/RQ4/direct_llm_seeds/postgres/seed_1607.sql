CREATE TYPE mytype AS (a int, b text); SELECT textout((SELECT ROW(1, 'nested')::mytype)::text);
