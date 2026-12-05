CREATE TYPE comp5 AS (nested comp1, label text); SELECT textout(ROW(ROW(1,'x')::comp1, 'nested')::comp5::text);
