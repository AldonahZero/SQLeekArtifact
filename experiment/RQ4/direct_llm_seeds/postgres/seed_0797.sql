CREATE TYPE inet_t AS (ip inet); SELECT textout(ROW('192.168.0.1/24'::inet)::inet_t::text);
