CREATE TYPE nested AS (id int, inner comp); SELECT textout(ROW(1, ROW(2, 'inner')::comp)::nested::text);
