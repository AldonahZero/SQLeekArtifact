CREATE TYPE rec AS (a int, b text, c numeric); SELECT textout(ROW(1, 'one', 1.0)::rec::text::text);
