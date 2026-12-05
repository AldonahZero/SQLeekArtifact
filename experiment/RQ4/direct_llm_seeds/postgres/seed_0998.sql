CREATE TYPE comp_inet AS (ip inet); SELECT textout(ROW('192.168.0.1'::inet)::comp_inet::text);
