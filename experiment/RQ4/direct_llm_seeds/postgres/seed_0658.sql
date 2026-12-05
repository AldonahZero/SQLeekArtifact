CREATE TYPE comp_h AS (j jsonb, s text); SELECT ROW('{"k":1}'::jsonb, 'json')::comp_h::text;
