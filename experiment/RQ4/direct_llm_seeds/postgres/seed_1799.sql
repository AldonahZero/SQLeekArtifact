CREATE TYPE comp19 AS (a int, b text); SELECT textout(textin(ROW(10,'group')::comp19::text)) GROUP BY 1;
