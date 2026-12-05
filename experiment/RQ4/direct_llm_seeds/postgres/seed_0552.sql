CREATE TYPE pair AS (a int, b text); SELECT textout(ROW(42, 'hello')::pair::text::text);
