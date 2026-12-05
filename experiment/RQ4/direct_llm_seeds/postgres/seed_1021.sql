CREATE TYPE comp10 AS (s text); SELECT textout(ROW('with newline' || chr(10) || 'inside')::comp10::text);
