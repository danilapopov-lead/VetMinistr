import os
import asyncio
from telethon import TelegramClient
from icecream import ic
import dotenv
from handler import register_handlers
from services.health_api import start_health_server
dotenv.load_dotenv() 
from pathlib import Path

API_ID = int(os.getenv("API_ID"))
API_HASH = os.getenv("API_HASH")
TELEGRAM_SESSION = str(Path("sessions" ) / os.getenv("TELEGRAM_SESSION", "anon"))



async def main():
    ic(TELEGRAM_SESSION, API_HASH, API_ID)
    client = TelegramClient(TELEGRAM_SESSION, API_ID, API_HASH)

    from services.llm import BankAssistant
    Assistant = BankAssistant(telegram_client=client)

    health_server = None
    health_task = None
    try:
        health_server, health_task = await start_health_server(client.is_connected)

        await client.start()
        register_handlers(client, Assistant)
        me = await client.get_me()
        ic(me.username, me.id)

        await client.run_until_disconnected()
    finally:
        if health_server is not None:
            health_server.should_exit = True
        if health_task is not None:
            await health_task

if __name__ == "__main__":
    asyncio.run(main())
