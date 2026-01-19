#from .message_handler import register as register_text_handler
#from .photo_handler import register as register_media_handler
from services.llm import BankAssistant
from icecream import ic
try:
    from handler.main_handler import register as main_register
except Exception as e:
    ic(f"[Telegram init skipped]: {e}")
    main_register = None




def register_handlers(client,Assistant:BankAssistant):
    # Регистрируем обработчики
    main_register(client,Assistant)
    #register_media_handler(client)
    #register_text_handler(client)
    
    
