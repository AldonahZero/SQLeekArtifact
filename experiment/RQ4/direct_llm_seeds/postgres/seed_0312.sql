CREATE TYPE money_pair AS (amount numeric, currency text); SELECT textout(ROW(123.45, 'USD')::money_pair::text::text);
