CREATE TYPE comp_f AS (b boolean, c char); SELECT ROW(true, 'A')::comp_f::text;
