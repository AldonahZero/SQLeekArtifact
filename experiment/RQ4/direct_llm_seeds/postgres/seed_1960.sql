CREATE TYPE comp5 AS (nested comp1, label text); SELECT textout(ROW(ROW(1,'inner')::comp1, 'outer')::comp5::text);
