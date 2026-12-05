from database import get_connection

conn = get_connection()
rows = conn.execute(
    "SELECT id, zone, node_id, temperature, smoke, flame, created_at "
    "FROM readings ORDER BY id DESC LIMIT 10"
).fetchall()
conn.close()

for row in rows:
    print(row)