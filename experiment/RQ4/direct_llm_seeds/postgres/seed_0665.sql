CREATE TYPE comp_o AS (m money, t text); SELECT ROW(12.34::money, 'money')::comp_o::text;
