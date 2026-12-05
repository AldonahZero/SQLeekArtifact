CREATE TYPE comp_c AS (n numeric, s varchar); SELECT ROW(3.14, 'pi')::comp_c::text;
