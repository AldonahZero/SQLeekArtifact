CREATE TYPE comp_f AS (nested comp_a, label text); SELECT textout(ROW(ROW(7, 'seven')::comp_a, 'nested')::comp_f::text);
