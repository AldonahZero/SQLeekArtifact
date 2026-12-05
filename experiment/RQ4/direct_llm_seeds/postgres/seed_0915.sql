CREATE TYPE comp4 AS (d date, ts timestamp); SELECT textout(ROW(DATE '2024-01-02', TIMESTAMP '2024-01-02 03:04:05')::comp4::text);
