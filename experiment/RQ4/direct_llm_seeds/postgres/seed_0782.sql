CREATE TYPE nested AS (p pair, note text); SELECT textout(ROW(ROW(2, 'two')::pair, 'n')::nested::text);
