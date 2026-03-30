import os
import json
import asyncio
import aiomysql
from dotenv import load_dotenv

load_dotenv()

async def check():
    try:
        pool = await aiomysql.create_pool(
            host=os.getenv('DB_HOST', 'localhost'),
            port=int(os.getenv('DB_PORT', 3306)),
            user=os.getenv('DB_USER'),
            password=os.getenv('DB_PASSWORD'),
            db=os.getenv('DB_NAME')
        )
        async with pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cur:
                await cur.execute('SELECT id, insurer, status FROM leads ORDER BY id DESC LIMIT 10')
                rows = await cur.fetchall()
                with open('db_check.json', 'w') as f:
                    json.dump(rows, f, indent=2)
                print(f"Successfully checked {len(rows)} leads.")
        pool.close()
        await pool.wait_closed()
    except Exception as e:
        with open('db_check_error.txt', 'w') as f:
            f.write(str(e))
        print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(check())
