CREATE TYPE nested AS (id int, label text); SELECT textout(ROW(42, 'answer')::nested::text);
