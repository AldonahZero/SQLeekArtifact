CREATE TYPE mytype AS (a int, b text); SELECT textout(ROW(1, 'x')::mytype::text);
