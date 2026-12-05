CREATE TYPE comp_r AS (t text, r record); SELECT textout(ROW('record', ROW(1,'z')::record)::comp_r::text);
