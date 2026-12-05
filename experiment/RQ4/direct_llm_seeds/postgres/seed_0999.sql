CREATE TYPE comp_money AS (m money); SELECT textout(ROW(123.45::money)::comp_money::text);
