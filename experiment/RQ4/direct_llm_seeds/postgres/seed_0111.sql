CREATE TYPE comp6 AS (a int, b text); SELECT textout(((SELECT ROW(1, 'sub')::comp6)::text)::textin);
