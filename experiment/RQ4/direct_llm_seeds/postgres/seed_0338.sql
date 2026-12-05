CREATE TYPE t5 AS (m text); SELECT textout(ROW('multi' || chr(10) || 'line')::t5::text);
