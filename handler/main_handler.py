from telethon import events, client, TelegramClient,functions, types
from filters import filter_chat_type
from services import get_photo_description,stt
from asyncio import sleep, create_task
from collections import defaultdict
from icecream import ic
import random
import asyncio
from telethon.tl.types import MessageMediaGeo, MessageMediaGeoLive


from telethon.tl.types import MessageMediaContact


# Глобальные переменные для таймеров и буферов сообщений
user_timers = {}
user_rating_timers = {}
user_buffers = defaultdict(list)
rand_first = 3
rand_second = 3
send_rating_filter = {}
from icecream import ic
from services.openai_service import tts_to_inputfile
from services.llm import BankAssistant 

def delete_thread_memory(saver, thread_id):
    # Получаем доступ к внутреннему словарю
    storage = saver.storage 
    
    # Собираем ключи для удаления (ключи могут быть сложными кортежами)
    keys_to_remove = [
        k for k in storage.keys() 
        if getattr(k, 'thread_id', None) == thread_id or (isinstance(k, str) and k == thread_id)
    ]
    
    # Удаляем
    for k in keys_to_remove:
        del storage[k]
    
    print(f"Удалено записей: {len(keys_to_remove)}")

# Использование
def register(client: TelegramClient, Assistant:BankAssistant):
    @client.on(events.NewMessage)
    @filter_chat_type(["private"])


    async def message_handler(event):
        try:
            isVoiceHave = None
            user_id = event.sender_id
            entity = await event.get_sender()
            entity2 = await event.get_input_sender()

            if event.text == "/delete_my_thread":
                checkpointer = Assistant.checkpointer
                thread_id = str(user_id)
                delete_thread_memory(checkpointer, thread_id)
                try:
                    delete_thread_memory(checkpointer, thread_id)
                    await client.send_message(user_id, "Миссия выполнена 🫡 я теперь тебя не знаю 😁")
                except Exception as ex:
                    await client.send_message(user_id, "я короче чет пошаманил и не работает. Сори лапки 🐾")
                return 


            if event.out:

                ic("пишу я")

                return 

                        # ПРАВИЛЬНЫЙ БЛОК
            # 1. Отменяем предыдущий таймер обработки, если он существует
            if user_id in user_timers:
                user_timers[user_id].cancel()

            # 2. ОТДЕЛЬНО отменяем предыдущий таймер оценки, если он существует
            if user_id in user_rating_timers:
                user_rating_timers[user_id].cancel()


            if event.text:

                reply_text = ""
                if event.reply_to_msg_id:  # Проверяем, есть ли reply
                    me = await client.get_me()
                    reply_msg = await event.get_reply_message()
                    if reply_msg:
                        reply_author = "меня" if reply_msg.sender_id == me.id else "клиента"
                        reply_content = reply_msg.raw_text or "[вложение/медиа]"
                        reply_text = f"(в ответ на сообщение от {reply_author}: {reply_content}) "

                user_buffers[user_id].append(reply_text + event.raw_text + f", message_id:{event.id}")
                ic(f"Добавлен текст от {user_id}: {reply_text}{event.raw_text}, message_id:{event.id}")
                isVoiceHave = False
            

            if event.photo:
                photo_descr = await get_photo_description(client, event.photo)
                user_buffers[user_id].append("[Получено фото, вот его описание: " + photo_descr + " ]")
                ic(f"Добавлено фото от {user_id}, {photo_descr}")



            if event.voice:
                result = await stt(voice=event.message.voice,telegramClient=client)
                user_buffers[user_id].append(result)
                ic(f"Добавлено голосовое сообщение от {user_id}")
               # isVoiceHave = True

            
            if isinstance(event.media, MessageMediaContact):
                contact = event.media
                user_buffers[user_id].append(f"Получен контакт: {contact.first_name}, {contact.last_name}, {contact.phone_number}")

            if isinstance(event.media, MessageMediaGeo):
                geo = event.media.geo
                lat = geo.lat
                lon = geo.long
                user_buffers[user_id].append(f"Получена геолокация: {lat}, {lon},")


            elif isinstance(event.media, MessageMediaGeoLive):
                geo = event.media.geo
                lat = geo.lat
                lon = geo.long
                ic("Живая геолокация:", lat, lon)


            await event.mark_read()
            user_timers[user_id] = create_task(start_processing(entity,user_id, client, entity2, event, Assistant, isVoiceHave))



        except Exception as ex:
            ic(ex)



async def send_rating(user_id, client:TelegramClient):
    
    delay = random.randint(250, 400)
    await sleep(delay)

    send_rating_filter[user_id] = True
    text = (
            "⭐ <b>Оцените наш сервис от 1 до 5</b> ⭐\n\n"
            "1️⃣ — очень плохо\n"
            "2️⃣ — плохо\n"
            "3️⃣ — нормально\n"
            "4️⃣ — хорошо\n"
            "5️⃣ — супер! 🚀\n\n"
            "<i>Напиши цифру в ответ</i>"
        )
    await client.send_message(user_id, text, parse_mode="html")

    user_rating_timers.pop(user_id, None)



async def start_processing(entity,user_id, client:TelegramClient, entity2, event, Assistant:BankAssistant, isVoiceHave):
    try:
        await sleep(random.randint(2,rand_first))
        state_of_vision = 'record-audio' if isVoiceHave else "typing"
        
        async with client.action(entity, state_of_vision):
            await sleep(random.randint(2,rand_second))


       #     ic(f"Таймер для пользователя {user_id} завершён. Начинаем обработку.")

            combined_data = "\n".join(user_buffers[user_id])
        
            reply = await Assistant.ask(combined_data, user_id, entity)

        
        if isVoiceHave:
            
            async with client.action(entity, "audio"):
                ic(reply)
                audio_buffer = await tts_to_inputfile(reply, client)

                await client.send_file(
                    user_id,  # замени на username/ID получателя
                    file=audio_buffer,
                    voice_note=True
                )

        else:
            if "~" in reply:
                replies = [r.strip() for r in reply.split("~") if r.strip()]
            else:
                replies = [reply.strip()]

            if replies:
                for msg in replies:
                    await asyncio.sleep(0.5)
                    await client.send_message(user_id, msg)

        user_buffers.pop(user_id, None)
        user_timers.pop(user_id, None)




    except Exception as e:
        ic(f"Ошибка обработки для {user_id}: {e}")



async def SendTelegramMessage(client,user_id, message):
        if "~" in message:
            replies = message.split("~")
        else:
            replies = [message]

        for line in replies:
            line = line.strip()
            if line:  # Проверяем, что строка не пустая
                await client.send_message(user_id, line)
                #ic(f"Отправлено сообщение пользователю {user_id}: {line}")
                
