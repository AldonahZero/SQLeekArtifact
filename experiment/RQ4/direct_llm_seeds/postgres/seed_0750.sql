CREATE TYPE comp20 AS (a int, b text); SELECT textout(ROW(1, 'nested')::comp20::text) FROM (SELECT textout(ROW(2,'inner')::comp20::text) AS inner_text) AS s;
