CREATE TYPE comp9 AS (d date, ts timestamp); SELECT textout(ROW('2024-01-01'::date, '2024-01-01 12:00'::timestamp)::comp9::text);
