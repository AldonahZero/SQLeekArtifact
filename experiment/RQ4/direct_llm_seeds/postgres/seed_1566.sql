CREATE TYPE comp_ts AS (t timestamp); SELECT textout(ROW('2024-01-01 12:00:00'::timestamp)::comp_ts::text);
