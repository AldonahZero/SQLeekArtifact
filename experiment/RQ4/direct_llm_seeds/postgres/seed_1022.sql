CREATE TYPE comp11 AS (s text); SELECT textout(ROW('with tab' || chr(9) || 'inside')::comp11::text);
