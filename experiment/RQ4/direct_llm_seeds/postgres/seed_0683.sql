CREATE TYPE comp_b AS (a text, b text); SELECT textout(ROW('foo', 'bar')::comp_b::text);
