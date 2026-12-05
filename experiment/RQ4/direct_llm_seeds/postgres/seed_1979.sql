CREATE TYPE nested AS (id int, info pair); CREATE TYPE pair AS (a int, b text); SELECT (ROW(1, ROW(2, 'nested')::pair)::nested)::text;
