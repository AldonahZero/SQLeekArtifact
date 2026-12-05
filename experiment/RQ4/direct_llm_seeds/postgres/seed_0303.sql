CREATE TYPE nested AS (id int, label text, flag boolean); SELECT textout(ROW(7, 'nested value', false)::nested::text::text);
