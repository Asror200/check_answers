from aiogram.fsm.state import State, StatesGroup


class RegisterState(StatesGroup):
    waiting_for_fullname = State()
    waiting_for_school = State()
    waiting_for_grade = State()


class CreateTestState(StatesGroup):
    waiting_for_name = State()
    waiting_for_answers = State()


class SolveTestState(StatesGroup):
    waiting_for_code = State()
    waiting_for_answers = State()


class EditTestState(StatesGroup):
    choosing_field = State()
    waiting_value = State()


class SetTimeState(StatesGroup):
    waiting_for_start = State()
    waiting_for_end = State()

class ResultMessageState(StatesGroup):

    waiting_for_text = State()


class BroadcastState(StatesGroup):
    broadcast_mode = State()

class WatermarkState(StatesGroup):

    waiting_for_text = State()

from aiogram.fsm.state import (
    StatesGroup,
    State
)

# =========================
# CERTIFICATE STATES
# =========================
# =========================
# CERTIFICATE STATES
# =========================
class CertificateState(StatesGroup):

    # CREATE
    title = State()

    text = State()

    percent = State()

    template = State()

    tests = State()

    # EDIT NAME
    edit_name = State()

    # EDIT TEXT
    edit_text = State()

    # EDIT PERCENT
    edit_percent = State()

    # EDIT TEMPLATE
    edit_template = State()

    # EDIT TESTS
    edit_tests = State()
