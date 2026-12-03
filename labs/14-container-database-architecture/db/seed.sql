CREATE TABLE items (
    item_id text PRIMARY KEY,
    name text NOT NULL,
    quantity integer NOT NULL CHECK (quantity >= 0)
);

INSERT INTO items (item_id, name, quantity)
VALUES ('notebook', 'Notebook', 8);
