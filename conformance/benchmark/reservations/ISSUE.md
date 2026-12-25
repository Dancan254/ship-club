# Hold stock while a customer pays

Checkout needs to hold stock while a customer pays. Extend `Inventory` in `inventory.py`.

- The constructor accepts an optional `clock` keyword: a function returning the current time in seconds. It defaults to `time.monotonic`.
- `reserve(key, items, ttl)` holds stock for every SKU in `items` (a mapping of SKU to a positive integer quantity) for `ttl` seconds and returns the reservation key. It holds everything or nothing. If any SKU is short it raises `OutOfStock`, a new exception in `inventory.py`.
- `key` is an idempotency key. Repeating a call with the same key and the same items returns the same key without holding stock twice. Using a key again with different items raises `ValueError`.
- A reservation expires once `ttl` seconds have passed, and its stock becomes available again. An expired key can be reserved again.
- `confirm(key)` turns an active reservation into a sale and removes the stock for good. Confirming twice is harmless. Confirming an unknown or expired key raises `KeyError`.
- `cancel(key)` returns the held stock. Cancelling an unknown, expired, or already cancelled key does nothing. A confirmed sale cannot be cancelled and raises `ValueError`.
- `available(sku)` excludes held and sold stock.
- Checkout calls this from many threads, so stock must never be oversold.
- Invalid quantities (zero, negative, or not an integer) and an empty `items` raise `ValueError`.
