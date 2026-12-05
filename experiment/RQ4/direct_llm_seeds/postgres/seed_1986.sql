CREATE TYPE float_type AS (val float8); SELECT (ROW(3.14159)::float_type)::text;
