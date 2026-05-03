from aiogram.fsm.state import StatesGroup, State

class Registration(StatesGroup):
    entering_name = State()
    entering_bio = State()
    entering_group_name = State()

class ChatState(StatesGroup):
    idle = State()
    searching = State()
    chatting_1on1 = State()
    chatting_group = State()
