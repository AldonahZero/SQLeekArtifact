CREATE TYPE comp5 AS (nested comp1, label text); SELECT textout(textin(ROW(ROW(1,'a')::comp1, 'outer')::comp5::text));
