CREATE TYPE comp8 AS (a text, b comp); SELECT textout(ROW('outer', ROW(9, 'inner')::comp)::comp8::text);
