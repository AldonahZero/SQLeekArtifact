CREATE TYPE nested AS (id int, inner comp); SELECT textout(textin(ROW(1, ROW(2, 'z')::comp)::nested::text));
