import os
import asyncio
from telethon import TelegramClient
from icecream import ic
import dotenv
from handler import register_handlers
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

    await client.start()
    register_handlers(client,Assistant)
    me = await client.get_me()
    ic(me.username, me.id)
    
    await client.run_until_disconnected()

if __name__ == "__main__":
    asyncio.run(main())
