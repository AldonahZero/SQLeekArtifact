CREATE TYPE comp AS (a int, b text); SELECT textout(text (ROW(1, 'αβγ 中文 🚀')::comp)::text);
