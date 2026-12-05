CREATE TYPE comp_n AS (r real, t text); SELECT ROW(1.5::real, 'real')::comp_n::text;
