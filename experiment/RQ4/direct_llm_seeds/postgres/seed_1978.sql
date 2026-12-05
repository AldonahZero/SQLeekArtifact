CREATE TYPE named AS (name text, age int); SELECT (ROW('Alice', 30)::named)::text;
