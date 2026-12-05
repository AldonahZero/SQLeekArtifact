CREATE TYPE emp AS (id int, name text, dept text); SELECT textout(ROW(101, 'Alice', 'Engineering')::emp::text::text);
