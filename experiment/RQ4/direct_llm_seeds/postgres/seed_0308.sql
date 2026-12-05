CREATE TYPE addr AS (street text, city text, zip text); SELECT textout(ROW('123 Main St', 'Springfield', '12345')::addr::text::text);
