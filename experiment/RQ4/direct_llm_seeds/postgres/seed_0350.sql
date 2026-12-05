CREATE TYPE t17 AS (a text); SELECT textout(ROW('tab' || chr(9) || 'sep')::t17::text);
