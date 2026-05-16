import os
import re

from datetime import datetime

from aiogram import Router, F
from aiogram.types import (
    Message,
    FSInputFile
)
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext

from states import (
    RegisterState,
    SolveTestState
)

from database import (
    get_test_by_code,
    add_user,
    get_user,
    add_result,
    has_user_solved_test,
    get_result_message,
    get_certificate_by_test
)

from utils.certificate import (
    generate_certificate
)

router = Router()


# =========================
# TEST TIME CHECK
# =========================
def check_test_time(test):

    now = datetime.now()

    start_time = test[5]
    end_time = test[6]

    # START TIME CHECK
    if start_time:

        start_dt = datetime.strptime(
            start_time,
            "%Y-%m-%d %H:%M"
        )

        if now < start_dt:

            return (
                f"⏳ Test hali boshlanmagan\n\n"
                f"🕒 Boshlanish vaqti:\n"
                f"{start_time}"
            )

    # END TIME CHECK
    if end_time:

        end_dt = datetime.strptime(
            end_time,
            "%Y-%m-%d %H:%M"
        )

        if now > end_dt:

            return (
                f"⛔ Test vaqti tugagan\n\n"
                f"🕒 Tugash vaqti:\n"
                f"{end_time}"
            )

    return None


# =========================
# START
# =========================

async def start(
    message: Message,
    state: FSMContext
):

    user = await get_user(
        message.from_user.id
    )

    # USER YO‘Q
    if not user:

        await message.answer(
            "Ism familiyangizni yuboring:"
        )

        await state.set_state(
            RegisterState.waiting_for_fullname
        )

        return

    # USER BOR
    await message.answer(
        "Test kodini yuboring:"
    )

    await state.set_state(
        SolveTestState.waiting_for_code
    )


# =========================
# FULLNAME
# =========================
@router.message(
    RegisterState.waiting_for_fullname
)
async def register_fullname(
    message: Message,
    state: FSMContext
):

    await state.update_data(
        fullname=message.text
    )

    await message.answer(
        "Maktabingiz raqamini yuboring:"
    )

    await state.set_state(
        RegisterState.waiting_for_school
    )


# =========================
# SCHOOL
# =========================
@router.message(
    RegisterState.waiting_for_school
)
async def register_school(
    message: Message,
    state: FSMContext
):

    await state.update_data(
        school=message.text
    )

    await message.answer(
        "Sinfingizni yuboring:\n\n"
        "Misol: 11-A"
    )

    await state.set_state(
        RegisterState.waiting_for_grade
    )


# =========================
# GRADE
# =========================
@router.message(
    RegisterState.waiting_for_grade
)
async def register_grade(
    message: Message,
    state: FSMContext
):

    data = await state.get_data()

    fullname = data["fullname"]
    school = data["school"]
    grade = message.text

    await add_user(
        message.from_user.id,
        fullname,
        school,
        grade
    )

    await message.answer(
        "✅ Ro‘yxatdan o‘tdingiz!\n\n"
        "Endi test kodini yuboring:"
    )

    await state.set_state(
        SolveTestState.waiting_for_code
    )


# =========================
# TEST CODE
# =========================
@router.message(
    SolveTestState.waiting_for_code
)
async def get_code(
    message: Message,
    state: FSMContext
):

    code = message.text.upper()

    test = await get_test_by_code(code)

    # TEST TOPILMADI
    if not test:

        await message.answer(
            "❌ Noto‘g‘ri kod"
        )

        return

    # TEST ACTIVE EMAS
    if test[4] == 0:

        await message.answer(
            "⛔ Bu test hozir yopilgan"
        )

        return

    # =========================
    # TIME CHECK
    # =========================
    time_error = check_test_time(test)

    if time_error:

        await message.answer(
            time_error
        )

        return

    # =========================
    # USER OLDIN ISHLAGANMI
    # =========================
    current_user = await get_user(
        message.from_user.id
    )

    already_solved = await has_user_solved_test(
        current_user[0],
        test[0]
    )

    if already_solved:

        await message.answer(
            "❌ Siz bu testni oldin ishlab bo‘lgansiz"
        )

        return

    # =========================
    # START TEST
    # =========================
    await state.update_data(
        test_id=test[0],
        correct_answers=test[3],
        test_start_time=datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )
    )

    await message.answer(
        "✍️ Javoblarni yuboring:\n\n"
        "Misol:\n"
        "1a2b3c4d"
    )

    await state.set_state(
        SolveTestState.waiting_for_answers
    )


# =========================
# ANSWER AJRATISH
# =========================
def extract_answers(text):

    return re.findall(
        r"[a-z]",
        text.lower()
    )


# =========================
# TEST TEKSHIRISH
# =========================
@router.message(
    SolveTestState.waiting_for_answers
)
async def check_answers(
    message: Message,
    state: FSMContext
):

    data = await state.get_data()

    # =========================
    # TO‘G‘RI JAVOBLAR
    # =========================
    correct = extract_answers(
        data["correct_answers"]
    )

    user_answers = extract_answers(
        message.text
    )

    # =========================
    # BALL HISOBLASH
    # =========================
    score = 0

    for c, u in zip(correct, user_answers):

        if c == u:
            score += 1

    # =========================
    # FOIZ
    # =========================
    total_questions = len(correct)

    percent = int(
        (score / total_questions) * 100
    )

    # =========================
    # VAQT HISOBLASH
    # =========================
    total_seconds = 0
    time_text = ""

    if data.get("test_start_time"):

        try:

            start_dt = datetime.strptime(
                data["test_start_time"],
                "%Y-%m-%d %H:%M"
            )

        except:

            try:

                start_dt = datetime.strptime(
                    data["test_start_time"],
                    "%Y-%m-%d %H:%M:%S"
                )

            except:

                start_dt = datetime.now()

        now = datetime.now()

        total_seconds = int(
            (now - start_dt).total_seconds()
        )

        if total_seconds < 0:
            total_seconds = 0

        minutes = total_seconds // 60
        seconds = total_seconds % 60

        time_text = (
            f"\n⏱ Vaqt: "
            f"{minutes} minut "
            f"{seconds} sekund"
        )

    # =========================
    # USER
    # =========================
    current_user = await get_user(
        message.from_user.id
    )

    # =========================
    # NATIJANI SAQLASH
    # =========================
    await add_result(

        current_user[0],

        data["test_id"],

        score,

        total_seconds

    )

    # =========================
    # RESULT MESSAGE
    # =========================
    result_message = await get_result_message(
        data["test_id"]
    )

    ad_text = ""

    if result_message:

        ad_text = (
            f"\n\n📢 {result_message}"
        )

    # =========================
    # USERGA NATIJA
    # =========================
    await message.answer(

        f"✅ Natija\n\n"

        f"📊 Ball: "
        f"{score}/{total_questions}\n"

        f"📈 Foiz: "
        f"{percent}%"

        f"{time_text}\n\n"

        f"🆕 Agar yangi test "
        f"ishlamoqchi bo‘lsangiz, "
        f"yangi test kodini yuboring."

        f"{ad_text}"
    )

    await state.set_state(
        SolveTestState.waiting_for_code
    )

    # =========================
    # CERTIFICATE CHECK
    # =========================
    certificate = await get_certificate_by_test(data["test_id"])

    if certificate:

        cert_id = certificate[0]
        title = certificate[1]
        text_template = certificate[2]
        min_percent = certificate[3]
        template_path = certificate[4]

        if percent >= min_percent:

            user = await get_user(message.from_user.id)

            output = f"cert_{user[0]}.png"

            # =========================
            # TEMPLATE DOWNLOAD (FIX)
            # =========================
            file = await message.bot.get_file(template_path)

            template_local = f"template_{cert_id}.png"

            await message.bot.download_file(
                file.file_path,
                template_local
            )

            # =========================
            # CERTIFICATE GENERATE
            # =========================
            generate_certificate(
                template_local,
                text_template,
                {
                    "fullname": user[2],
                    "school": user[3],
                    "grade": user[4]
                },
                {
                    "score": score,
                    "total": total_questions,
                    "title": title
                },
                output
            )

            await message.answer_photo(
                FSInputFile(output),
                caption=f"🏆 Sertifikat: {title}"
            )

            # =========================
            # CLEAN FILES
            # =========================
            if os.path.exists(output):
                os.remove(output)

            if os.path.exists(template_local):
                os.remove(template_local)

    # =========================
    # STATE
    # =========================
    await state.set_state(
        SolveTestState.waiting_for_code
    )
