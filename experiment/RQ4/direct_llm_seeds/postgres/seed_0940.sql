CREATE TYPE comp10 AS (n int); SELECT textout(((SELECT (ROW(42)::comp10)::text))::textin);
