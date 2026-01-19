from config import OPENAI_KEY
from openai import AsyncOpenAI
import base64
from io import BytesIO
from icecream import ic
from dotenv import load_dotenv
load_dotenv()
import io




openai_client = AsyncOpenAI(api_key=OPENAI_KEY, default_headers={"OpenAI-Beta": "assistants=v2"})

# openai_client = AsyncOpenAI(
#             api_key=os.getenv("OPENROUTER_API_KEY"),
#             base_url="https://openrouter.ai/api/v1" )

async def get_message(messages: dict) -> str:
    return messages.data[0].content[0].text.value

async def get_history(messages:dict) -> dict:
    pass


import io
import os
import tempfile
from telethon.tl.types import InputFile

async def tts_to_inputfile(text: str, client) -> InputFile:
    # создаём временный файл и получаем путь
    fd, tmp_path = tempfile.mkstemp(suffix=".ogg")
    os.close(fd)
    try:
        # генерим речь и пишем СРАЗУ в файл по пути
        async with openai_client.audio.speech.with_streaming_response.create(
            model="tts-1-hd",
            voice="nova",
            input=text,
            speed=1,
            response_format="opus",  # для voice note лучше OGG/Opus
        ) as resp:
            await resp.stream_to_file(tmp_path)  # <-- путь, не BytesIO!

        # читаем в память и загружаем в Telegram
        with open(tmp_path, "rb") as f:
            data = f.read()

        input_file = await client.upload_file(data, file_name="voice.ogg")
        return input_file
    finally:
        try:
            os.remove(tmp_path)
        except OSError:
            pass




async def stt(voice,telegramClient ):
        voice_data = BytesIO()
        await telegramClient.download_media(voice, file=voice_data)
        voice_data.seek(0)
        voice_data.name = "voice_message.ogg"
        
        transcription = await openai_client.audio.transcriptions.create(
            model="whisper-1", 
            prompt="The language must be either Russian, Uzbek, or English. Detect the language automatically.",
            file=voice_data, 
            response_format="text"
        )
        return transcription

async def get_photo_description(telegramClient,photo) -> str:
        
        photo_stream = BytesIO()
        await telegramClient.download_media(photo, file=photo_stream)
        photo_stream.seek(0)
        base64_image = base64.b64encode(photo_stream.read()).decode('utf-8')
        photo_stream.close()
        image_data_url = f"data:image/jpeg;base64,{base64_image}"
        content = await openai_client.chat.completions.create(
        model="gpt-4o-mini",

        
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": '''Внимательно изучи фотку и опиши ее
                          '''
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": image_data_url,
                        }
                    }
                ]
            }
        ],
        max_tokens=300
        )
        
        return content.choices[0].message.content

