import os
from dotenv import load_dotenv
from telethon import functions, types


from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent, InjectedState
from langgraph.checkpoint.memory import InMemorySaver
from langchain_core.messages import HumanMessage
from telethon.tl.types import InputMediaGeoPoint, InputGeoPoint
from telethon.tl.types import InputPeerUser
from typing import Annotated
from langgraph.graph import  add_messages


from services.promt import promt
from pydantic import BaseModel


from telethon.tl.types import (
    User,
    Chat,
    Channel,
    InputPeerUser,
    InputPeerChannel,
    InputPeerChat,
)

from langgraph.prebuilt.chat_agent_executor import RemainingSteps
class State(BaseModel):
    messages: Annotated[list, add_messages]
    remaining_steps: RemainingSteps
    entity:dict


from icecream import ic


class BankAssistant:
    def __init__(self, data_path: str = "./bank_data/", telegram_client = None):
        self.telegram_client = telegram_client
        load_dotenv()
        assert os.getenv("OPENROUTER_API_KEY"), "Нет OPENROUTER_API_KEY в .env"

        # LLM
        self.llm = ChatOpenAI(
            model="google/gemini-3-flash-preview",
            api_key=os.getenv("OPENROUTER_API_KEY"),
            base_url="https://openrouter.ai/api/v1",
            temperature=0.2,
        )

        self.checkpointer = InMemorySaver()

        tools = [ self.send_geo_location, self.send_reactions, self.get_oked, self.get_terr]

        self.agent = create_react_agent(
            model=self.llm,
            tools=tools,
            prompt=promt,
            checkpointer=self.checkpointer,
            state_schema=State,
        )


    async def get_oked(self):
        """
        Возвращает список ОКЕДов и соответствующих им данных. Используй чтобы убедится что у клиента правильный ОКЕД.
        """
        data = [
            {
                "group": "01.1",
                "class": "01.11",
                "subclass": "01.11.1",
                "name": "Выращивание зерновых культур (кроме риса)",
                "oked": ["01111"],
                "okonh": ["21110"]
            },
            {
                "group": "01.1",
                "class": "01.11",
                "subclass": "01.11.2",
                "name": "Выращивание бобовых культур",
                "oked": ["01121", "01119"],
                "okonh": ["21110"]
            },
            {
                "group": "01.1",
                "class": "01.11",
                "subclass": "01.11.3",
                "name": "Выращивание масличных культур и их семян",
                "oked": ["01113"],
                "okonh": ["21160"]
            },

            {
                "group": "01.1",
                "class": "01.12",
                "subclass": "01.12.0",
                "name": "Выращивание риса",
                "oked": ["01111"],
                "okonh": ["21110"]
            },

            {
                "group": "01.1",
                "class": "01.13",
                "subclass": "01.13.1",
                "name": "Выращивание овощей",
                "oked": ["01119", "01121"],
                "okonh": ["21120", "21130"]
            },
            {
                "group": "01.1",
                "class": "01.13",
                "subclass": "01.13.2",
                "name": "Выращивание бахчевых",
                "oked": ["01119", "01121"],
                "okonh": ["21190"]
            },
            {
                "group": "01.1",
                "class": "01.13",
                "subclass": "01.13.3",
                "name": "Выращивание корнеплодов и клубнеплодов с высоким содержанием крахмала и инулина и их семян",
                "oked": ["01119", "01121"],
                "okonh": ["21120", "21130"]
            },
            {
                "group": "01.1",
                "class": "01.13",
                "subclass": "01.13.9",
                "name": "Выращивание прочих корне- и клубнеплодных культур и их семян, грибов и трюфелей",
                "oked": ["01121", "01119"],
                "okonh": ["21120", "21130", "21190"]
            },

            {
                "group": "01.1",
                "class": "01.14",
                "subclass": "01.14.0",
                "name": "Выращивание сахарного тростника",
                "oked": ["01119"],
                "okonh": ["21190"]
            },
            {
                "group": "01.1",
                "class": "01.15",
                "subclass": "01.15.0",
                "name": "Выращивание табака",
                "oked": ["01119"],
                "okonh": ["21190"]
            },

            {
                "group": "01.1",
                "class": "01.16",
                "subclass": "01.16.1",
                "name": "Выращивание хлопчатника",
                "oked": ["01112"],
                "okonh": ["21150"]
            },
            {
                "group": "01.1",
                "class": "01.16",
                "subclass": "01.16.2",
                "name": "Выращивание льна",
                "oked": ["01119"],
                "okonh": ["21190"]
            },
            {
                "group": "01.1",
                "class": "01.16",
                "subclass": "01.16.9",
                "name": "Выращивание прочих прядильных (лубяных) культур",
                "oked": ["01119"],
                "okonh": ["21190"]
            },

            {
                "group": "01.1",
                "class": "01.19",
                "subclass": "01.19.1",
                "name": "Выращивание кормовых культур и их семян",
                "oked": ["01114"],
                "okonh": ["21170"]
            },
            {
                "group": "01.1",
                "class": "01.19",
                "subclass": "01.19.2",
                "name": "Выращивание цветов и их семян",
                "oked": ["01122"],
                "okonh": ["21190"]
            },
            {
                "group": "01.1",
                "class": "01.19",
                "subclass": "01.19.9",
                "name": "Выращивание прочих немноголетних культур, не включенных в другие категории",
                "oked": ["01122"],
                "okonh": ["21190"]
            },

            {
                "group": "01.2",
                "class": "01.21",
                "subclass": "01.21.0",
                "name": "Выращивание винограда",
                "oked": ["01130"],
                "okonh": ["21140"]
            },
            {
                "group": "01.2",
                "class": "01.22",
                "subclass": "01.22.0",
                "name": "Выращивание тропических и субтропических фруктов",
                "oked": ["01130"],
                "okonh": ["21140"]
            },
            {
                "group": "01.2",
                "class": "01.23",
                "subclass": "01.23.0",
                "name": "Выращивание цитрусовых фруктов",
                "oked": ["01130"],
                "okonh": ["21140"]
            },
            {
                "group": "01.2",
                "class": "01.24",
                "subclass": "01.24.0",
                "name": "Выращивание косточковых и семечковых плодов",
                "oked": ["01130"],
                "okonh": ["21140"]
            },
            {
                "group": "01.2",
                "class": "01.25",
                "subclass": "01.25.0",
                "name": "Выращивание прочих видов плодовых деревьев, кустарников и орехов",
                "oked": ["01130", "01122"],
                "okonh": ["21140", "21190"]
            },
            {
                "group": "01.2",
                "class": "01.26",
                "subclass": "01.26.0",
                "name": "Выращивание масленичных фруктов",
                "oked": ["01130", "01119"],
                "okonh": ["21140", "21190"]
            },
            {
                "group": "01.2",
                "class": "01.27",
                "subclass": "01.27.0",
                "name": "Выращивание культур для производства напитков",
                "oked": ["01130"],
                "okonh": ["21190"]
            },
            {
                "group": "01.2",
                "class": "01.28",
                "subclass": "01.28.0",
                "name": "Выращивание специй, ароматических, сильнодействующих наркотических и фармацевтических культур",
                "oked": ["01130", "01119", "01121"],
                "okonh": ["21190"]
            },
            {
                "group": "01.2",
                "class": "01.29",
                "subclass": "01.29.0",
                "name": "Выращивание прочих многолетних культур",
                "oked": ["02011", "01119"],
                "okonh": ["31100", "21190"]
            },

            {
                "group": "01.3",
                "class": "01.30",
                "subclass": "01.30.0",
                "name": "Производство продукции питомников",
                "oked": ["01122"],
                "okonh": ["21190"]
            },

            {
                "group": "01.4",
                "class": "01.41",
                "subclass": "01.41.0",
                "name": "Разведение молочных пород крупного рогатого скота",
                "oked": ["01210"],
                "okonh": ["21210"]
            },
            {
                "group": "01.4",
                "class": "01.42",
                "subclass": "01.42.0",
                "name": "Разведение прочих пород крупного рогатого скота и буйволов",
                "oked": ["01210"],
                "okonh": ["21210"]
            },
            {
                "group": "01.4",
                "class": "01.43",
                "subclass": "01.43.1",
                "name": "Разведение лошадей",
                "oked": ["01224"],
                "okonh": ["21250"]
            },
            {
                "group": "01.4",
                "class": "01.43",
                "subclass": "01.43.2",
                "name": "Разведение ослов, мулов и лошаков и прочих копытных пород",
                "oked": ["01225"],
                "okonh": ["21250"]
            },
            {
                "group": "01.4",
                "class": "01.44",
                "subclass": "01.44.0",
                "name": "Разведение верблюдов и верблюдовых",
                "oked": ["01254"],
                "okonh": ["21250"]
            },
            {
                "group": "01.4",
                "class": "01.45",
                "subclass": "01.45.1",
                "name": "Разведение овец каракульских пород",
                "oked": ["01221"],
                "okonh": ["21230"]
            },
            {
                "group": "01.4",
                "class": "01.45",
                "subclass": "01.45.2",
                "name": "Разведение овец, кроме каракульских пород",
                "oked": ["01222"],
                "okonh": ["21230"]
            },
            {
                "group": "01.4",
                "class": "01.45",
                "subclass": "01.45.3",
                "name": "Разведение коз",
                "oked": ["01223"],
                "okonh": ["21230"]
            }
            ]
        return data
    
    
    async def get_terr(self):
        """
        Возвращает список территориальных управлений ветеринарии Узбекистана с контактной информацией.
        """

        data = [
  {
    "region": "Республика Каракалпакстан",
    "department": "Управление по Республике Каракалпакстан",
    "person": "Кайпанов Махмуд Тенгелович",
    "position": "Начальник",
    "phone": "(0361) 224-06-36",
    "email": "kkr@vetgov.uz",
    "working_hours": "Понедельник - Пятница 09:00 - 12:00"
  },
  {
    "region": "Андижанская область",
    "department": "Управление по Андижанской области",
    "person": "Каюмов Дилмуроджон Хамидуллаевич",
    "position": "Начальник",
    "phone": "(74) 228-32-00",
    "email": "andijan@vetgov.uz",
    "working_hours": "Понедельник - Пятница 09:00 - 12:00"
  },
  {
    "region": "Бухарская область",
    "department": "Управление по Бухарской области",
    "person": "Рахматов Носир Абдиллоевич",
    "position": "Начальник управления",
    "phone": "(65) 228-44-66",
    "email": "bukhara@vetgov.uz",
    "working_hours": "null"
  },
  {
    "region": "Джизакская область",
    "department": "Управление по Джизакской области",
    "person": "Муратов Рустам Шавкатович",
    "position": "Начальник управления",
    "phone": "(72) 222-35-10",
    "email": "jizzax@vetgov.uz",
    "working_hours": "Понедельник - Пятница 09:00 - 12:00"
  },
  {
    "region": "Кашкадарьинская область",
    "department": "Управление по Кашкадарьинской области",
    "person": "Эшматов Шухрат Очилович",
    "position": "Начальник управления",
    "phone": "(75) 224-10-27",
    "email": "jizzax@vetgov.uz",
    "working_hours": "Понедельник - Пятница 09:00 - 12:00"
  },
  {
    "region": "Навоийская область",
    "department": "Управление по Навоийской области",
    "person": "Низамов Ойбек",
    "position": "Начальник управления",
    "phone": "(79) 221-02-84",
    "email": "navoiy@vetgov.uz",
    "working_hours": "Понедельник - Пятница 09:00 - 12:00"
  },
  {
    "region": "Наманганская область",
    "department": "Управление по Наманганской области",
    "person": "ВАКАНТ",
    "position": "Начальник управления",
    "phone": "null",
    "email": "null",
    "working_hours": "Понедельник - Пятница 09:00 - 12:00"
  },
  {
    "region": "Самаркандская область",
    "department": "Управление по Самаркандской области",
    "person": "Амонов Зухриддин Ҳамроқул ўғли",
    "position": "Начальник управления",
    "phone": "(66) 233-70-40",
    "email": "samarkand@vetgov.uz",
    "working_hours": "null"
  },
  {
    "region": "Сурхандарьинская область",
    "department": "Управление по Сурхандарьинской области",
    "person": "Юсупов Абдумалик Абдурахмонович",
    "position": "Начальник управления",
    "phone": "(0-376) 221-42-39",
    "email": "surxondaryo@vetgov.uz",
    "working_hours": "Понедельник - Пятница 09:00 - 12:00"
  },
  {
    "region": "Сырдарьинская область",
    "department": "Управление по Сырдарьинской области",
    "person": "Махатов Илхомжон Йулдашевич",
    "position": "Начальник управления",
    "phone": "(0-367) 227-39-07",
    "email": "sirdaryo@vetgov.uz",
    "working_hours": "Понедельник - Пятница 09:00 - 12:00"
  },
  {
    "region": "Сырдарьинская область",
    "department": "Управление по Сырдарьинской области",
    "person": "Умирзаков Умуркул Байбутаевич",
    "position": "Заместитель начальника управления",
    "phone": "(0-367) 227-39-38",
    "email": "sirdaryo@vetgov.uz",
    "working_hours": "null",
  },
  {
    "region": "Ферганская область",
    "department": "Управление по Ферганской области",
    "person": "Турсунов Убайдулла Мусаевич",
    "position": "Начальник управления",
    "phone": "(73) 226-07-94",
    "email": "fergana@vetgov.uz",
    "working_hours": "Понедельник - Пятница 09:00 - 12:00"
  },
  {
    "region": "Ташкентская область",
    "department": "Управление по Ташкентской области",
    "person": "Отабоев Хожиакбар Эркабоевич",
    "position": "Начальник управления",
    "phone": "(55) 900-60-46",
    "email": "tashkent@vetgov.uz",
    "working_hours": "Понедельник - Пятница 09:00 - 12:00"
  },
  {
    "region": "Хорезмская область",
    "department": "Управление по Хорезмской области",
    "person": "Абидов Шерзод Худайберганович",
    "position": "Начальник управления",
    "phone": "(862) 228-27-18",
    "email": "khorezm@vetgov.uz",
    "website": "https://gov.uz/vetgov",
    "working_hours": "Понедельник 10:00 - 13:00"
  },
  {
    "region": "город Ташкент",
    "department": "Управление по городу Ташкент",
    "person": "Шакаров Шараф Набиевич",
    "position": "Начальник управления",
    "phone": "71-250-03-75",
    "email": "tashkentcity@vetgov.uz",
    "working_hours": "Понедельник - Пятница 09:00 - 12:00"
  }
]
        return data



    async def send_reactions(self,message_id:int, emotion_id:int,state:Annotated[State, InjectedState]):
        """Отправляет реакцию на сообщения человека. 
            Message_id - номер сообщения на которое хочется поставить реакцию,
            emotion_id - номер эмоции которую хочется поставить всего их:
            0 - Человек говорит спасибо и благодарит за сервис
            1 - Вы о чем то договорились или он ущел подумать не спамь на приветствия и тд
            2 - Человек оскорбляет вас матери грубит и тд(ставь на оскорбление)
            Правила использования. Используй если видишь в этом надобность для проявления эмоций 
            Твоя задача найти эту тонкую грань и использовать реакцию не постояно а когда необходимо и будет уместно. 
            Ты исползьуешь реакцию только в этих трех случаях и не более ни в каких других. И очень редко. Не спамь ими
                    """

        try:
            entity = InputPeerUser(user_id=state.entity["peer_id"], access_hash=state.entity["access_hash"])
            pack = ["👍","🤝","😐"]
            ic(pack[emotion_id], message_id)
            await self.telegram_client(functions.messages.SendReactionRequest(
                    peer=entity,
                    msg_id=int(message_id),  # ID нужного сообщения
                    reaction=[types.ReactionEmoji(emoticon=pack[emotion_id])],
                    big=False,
                )) 
            
        except Exception as ex:
            ic(ex)
        return "все ок"

        


    async def send_geo_location(self,number:int,state:Annotated[State, InjectedState]):

        """Отправляет геолокацию территориального управления ветеринарии по номеру.
        1 - Государственный комитет ветеринарии Ташкент"""
        try:
            entity = InputPeerUser(user_id=state.entity["peer_id"], access_hash=state.entity["access_hash"])


            locations = {
                
    1: {
        "lat":41.26996854813927,
        "lon": 69.24909518657954, 
        "info": "Государственный комитет ветеринарии Ташкент",
    },
}

            loc = locations[number]

            async with self.telegram_client.action(entity, "location"):

                await self.telegram_client.send_file(
                    entity=entity, 
                    file=InputMediaGeoPoint(
                    geo_point=InputGeoPoint(
                    lat=loc["lat"],
                    long=loc["lon"]
                    )
                    ),
                    caption=loc["info"]

                                )

            return "успешно отправленно спроси нужна ли еще с чем то помощь если необходимо"
        except Exception as ex:
            ic(ex)


    async def ask(self, query: str, thread_id, entity) -> str:
        self.config = {"configurable": {"thread_id": thread_id}}

        if isinstance(entity, (User, Chat, Channel)):
            peer_id = entity.id
            access_hash = getattr(entity, "access_hash", None)
        elif isinstance(entity, InputPeerUser):
            peer_id = entity.user_id
            access_hash = getattr(entity, "access_hash", None)
        elif isinstance(entity, InputPeerChannel):
            peer_id = entity.channel_id
            access_hash = getattr(entity, "access_hash", None)
        elif isinstance(entity, InputPeerChat):
            peer_id = entity.chat_id
            access_hash = None
        else:
            raise TypeError(f"Неизвестный тип entity: {type(entity)}")
        
        entity2 = {
            "peer_id": peer_id,
            "access_hash": access_hash
        }

        response = await self.agent.ainvoke(
            {"messages": [HumanMessage(content=query)], "entity":entity2}, self.config
        )

        from icecream import ic
       # ic(response)

        if "messages" in response:
            return response["messages"][-1].content
        return "Ошибка: ответа нет"



