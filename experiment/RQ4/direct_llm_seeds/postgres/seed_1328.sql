CREATE TYPE nested AS (p pair, q text); SELECT textout(ROW(ROW(2, 'y')::pair, 'z')::nested);
