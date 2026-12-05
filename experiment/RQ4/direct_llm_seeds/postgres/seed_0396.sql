CREATE TYPE comp11 AS (a int, b text); SELECT textout(ROW(11, 'eleven')::comp11::text) UNION ALL SELECT textout(ROW(12, 'twelve')::comp11::text);
