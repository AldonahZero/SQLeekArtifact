CREATE TYPE empty AS (); SELECT (ROW()::empty)::text;
