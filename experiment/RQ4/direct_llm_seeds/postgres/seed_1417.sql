CREATE TYPE comp6 AS (s text); SELECT textout(ROW('line1' || chr(10) || 'line2')::comp6::text);
