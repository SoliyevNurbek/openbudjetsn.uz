from aiogram.fsm.state import State, StatesGroup


class UserFlow(StatesGroup):
    waiting_for_phone = State()
    waiting_for_vote_confirmation = State()
    waiting_for_otp = State()
    waiting_for_withdraw_message = State()


class AdminFlow(StatesGroup):
    waiting_for_broadcast_text = State()
    waiting_for_project_id = State()
    waiting_for_description = State()
    waiting_for_vote_payment = State()
    waiting_for_referral_payment = State()
    waiting_for_new_admin_id = State()
