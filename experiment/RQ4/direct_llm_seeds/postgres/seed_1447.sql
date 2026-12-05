CREATE TYPE comp AS (a int, b text); SELECT textout(text (ROW(1, 'a''b''c')::comp)::text);
