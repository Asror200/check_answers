import datetime
import random
import string
import os
from aiogram import Router, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.utils.keyboard import InlineKeyboardBuilder

from helper import parse_datetime
from config import ADMIN_ID
from states import CreateTestState, EditTestState, SetTimeState, ResultMessageState, BroadcastState, WatermarkState, \
    CertificateState

from reportlab.lib import colors

from reportlab.lib.styles import getSampleStyleSheet

from reportlab.lib.pagesizes import A4


from openpyxl import Workbook
from openpyxl.styles import (
    Font,
    Alignment,
    PatternFill,
    Border,
    Side
)
from database import (
    add_test,
    get_all_tests,
    get_test_results,
    delete_test,
    edit_test_answers,
    activate_test,
    deactivate_test,
    set_test_time, remove_result_message, set_result_message, get_all_users, edit_test_name, get_test_results_for_excel,
    get_test_by_id, get_global_watermark, set_global_watermark, remove_global_watermark,
    get_certificate_tests, get_all_certificates, connect_certificate_to_test, add_certificate
)


from aiogram.types import (
    Message,
    CallbackQuery
)

from keyboards.admin_keyboard import (
    admin_menu_keyboard,
    admin_tests_keyboard,
    test_detail_keyboard,
    results_pagination_keyboard,
     certificates_panel_keyboard, back_keyboard
)

from aiogram.types import FSInputFile

from reportlab.platypus import (
    SimpleDocTemplate,
    Table,
    TableStyle,
    Paragraph,
    Spacer
)

router = Router()


def generate_code():
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=5))


@router.message(Command("createtest"))
async def create_test(message: Message, state: FSMContext):

    if message.from_user.id != ADMIN_ID:
        return

    await message.answer("Test nomini yuboring:")
    await state.set_state(CreateTestState.waiting_for_name)


@router.message(CreateTestState.waiting_for_name)
async def test_name(message: Message, state: FSMContext):

    await state.update_data(test_name=message.text)

    await message.answer(
        "To‘g‘ri javoblarni yuboring:\n\n"
        "Misol uchun:\n"
        "1a2b3c4d"
    )

    await state.set_state(CreateTestState.waiting_for_answers)


@router.message(CreateTestState.waiting_for_answers)
async def test_answers(message: Message, state: FSMContext):

    data = await state.get_data()

    test_name = data["test_name"]
    answers = message.text.lower()

    code = generate_code()

    await add_test(test_name, code, answers)

    await message.answer(
        f"✅ Test yaratildi\n\n"
        f"📚 Test: {test_name}\n"
        f"🔑 Kod: {code}"
    )

    await state.clear()


# BARCHA TESTLAR
@router.message(Command("tests"))
async def all_tests(message: Message):

    if message.from_user.id != ADMIN_ID:
        return

    tests = await get_all_tests()

    if not tests:

        await message.answer(
            "❌ Testlar mavjud emas"
        )

        return

    text = "📚 Testlar ro‘yxati\n\n"

    for test in tests:

        text += (
            f"🆔 ID: {test[0]}\n"
            f"📖 Nomi: {test[1]}\n"
            f"🔑 Kod: {test[2]}\n\n"
        )

    text += f"📊 Jami testlar: {len(tests)}"


    await message.answer(text)


# TEST NATIJALARI
@router.message(Command("results"))
async def results_command(message: Message):

    if message.from_user.id != ADMIN_ID:
        return

    args = message.text.split()

    if len(args) < 2:

        await message.answer(
            "Foydalanish:\n"
            "/results TEST_ID"
        )

        return

    test_id = args[1]

    results = await get_test_results(test_id)

    if not results:

        await message.answer(
            "❌ Natijalar topilmadi"
        )

        return

    text = "🏆 TEST NATIJALARI\n\n"

    place = 1

    for result in results:

        score = result[0]
        spent_time = result[1]

        fullname = result[2]
        school = result[3]
        grade = result[4]

        text += (
            f"{place}) {fullname}\n"
            f"🏫 {school}\n"
            f"🎓 {grade}\n"
            f"📊 Ball: {score}\n"
            f"⏱ Vaqt: {spent_time} sek\n\n"
        )

        place += 1

    await message.answer(text)

# TEST DELETE
@router.message(Command("deletetest"))
async def delete_test_command(
    message: Message
):

    if message.from_user.id != ADMIN_ID:
        return

    args = message.text.split()

    if len(args) < 2:

        await message.answer(
            "Foydalanish:\n"
            "/deletetest TEST_ID"
        )

        return

    test_id = args[1]

    await delete_test(test_id)

    await message.answer(
        "✅ Test o‘chirildi"
    )


# TEST EDIT
@router.message(Command("editanswers"))
async def edit_answers_command(
    message: Message
):

    if message.from_user.id != ADMIN_ID:
        return

    args = message.text.split(
        maxsplit=2
    )

    if len(args) < 3:

        await message.answer(
            "Foydalanish:\n"
            "/editanswers TEST_ID YANGI_JAVOB"
        )

        return

    test_id = args[1]
    new_answers = args[2].lower()

    await edit_test_answers(
        test_id,
        new_answers
    )

    await message.answer(
        "✅ Javoblar yangilandi"
    )


# TESTNI YOPISH
@router.message(Command("deactivate"))
async def deactivate_command(
    message: Message
):

    if message.from_user.id != ADMIN_ID:
        return

    args = message.text.split()

    if len(args) < 2:

        await message.answer(
            "Foydalanish:\n"
            "/deactivate TEST_ID"
        )

        return

    test_id = args[1]

    await deactivate_test(test_id)

    await message.answer(
        "⛔ Test yopildi"
    )

# TESTNI OCHISH
@router.message(Command("activate"))
async def activate_command(
    message: Message
):

    if message.from_user.id != ADMIN_ID:
        return

    args = message.text.split()

    if len(args) < 2:

        await message.answer(
            "Foydalanish:\n"
            "/activate TEST_ID"
        )

        return

    test_id = args[1]

    await activate_test(test_id)

    await message.answer(
        "✅ Test aktiv qilindi"
    )


# ADMIN PANEL
@router.message(Command("admin"))
async def admin_panel(message: Message):

    if message.from_user.id != ADMIN_ID:
        return

    await message.answer(
        "🛠 ADMIN PANEL",
        reply_markup=admin_menu_keyboard()
    )




# CREATE TEST BUTTON
@router.callback_query(
    lambda c: c.data == "admin_create_test"
)
async def create_test_button(
    callback: CallbackQuery,
    state: FSMContext
):

    await callback.message.answer(
        "Test nomini yuboring:"
    )

    await state.set_state(
        CreateTestState.waiting_for_name
    )

    await callback.answer()


# RESULTS INFO
@router.callback_query(
    lambda c: c.data == "admin_results"
)
async def results_info(
    callback: CallbackQuery
):

    await callback.message.answer(
        "Natijalarni ko‘rish uchun:\n\n"
        "/results TEST_ID\n\n"
        "Misol:\n"
        "/results 1"
    )

    await callback.answer()


# EDIT INFO
@router.callback_query(
    lambda c: c.data == "admin_edit"
)
async def edit_info(
    callback: CallbackQuery
):

    await callback.message.answer(
        "Javoblarni o‘zgartirish:\n\n"
        "/editanswers TEST_ID YANGI_JAVOB\n\n"
        "Misol:\n"
        "/editanswers 1 1a2b3c4d"
    )

    await callback.answer()


# DELETE INFO
@router.callback_query(
    lambda c: c.data == "admin_delete"
)
async def delete_info(
    callback: CallbackQuery
):

    await callback.message.answer(
        "Test o‘chirish:\n\n"
        "/deletetest TEST_ID\n\n"
        "Misol:\n"
        "/deletetest 1"
    )

    await callback.answer()


# DEACTIVATE INFO
@router.callback_query(
    lambda c: c.data == "admin_deactivate"
)
async def deactivate_info(
    callback: CallbackQuery
):

    await callback.message.answer(
        "Testni yopish:\n\n"
        "/deactivate TEST_ID\n\n"
        "Misol:\n"
        "/deactivate 1"
    )

    await callback.answer()

# ACTIVATE INFO
@router.callback_query(
    lambda c: c.data == "admin_activate"
)
async def activate_info(
    callback: CallbackQuery
):

    await callback.message.answer(
        "Testni ochish:\n\n"
        "/activate TEST_ID\n\n"
        "Misol:\n"
        "/activate 1"
    )

    await callback.answer()

# =========================
# ADMIN TESTS LIST
# =========================
@router.callback_query(lambda c: c.data == "admin_tests")
async def show_tests(callback: CallbackQuery):

    tests = await get_all_tests()

    if not tests:

        await callback.message.edit_text(
            "❌ Testlar halicha mavjud emas"
        )

        await callback.answer()
        return

    await callback.message.edit_text(
        f"📚 TESTLAR ({len(tests)})",
        reply_markup=admin_tests_keyboard(tests)

    )


    await callback.answer()


# =========================
# TEST DETAIL
# =========================
@router.callback_query(
    lambda c: (
        c.data.startswith("test_")
        and not c.data.startswith("test_delete_")
        and not c.data.startswith("test_activate_")
        and not c.data.startswith("test_deactivate_")
        and not c.data.startswith("test_results_")
        and not c.data.startswith("test_edit_")
        and not c.data.startswith("test_time_")
        and not c.data.startswith("test_resultmsg_")
        and not c.data.startswith("test_removemsg_")
        and not c.data.startswith("admin_broadcast")
        and not c.data.startswith("excel_")
        and not c.data.startswith("pdf_")
        and not c.data.startswith("add_watermark")
        and not c.data.startswith("remove_watermark")
        and not c.data.startswith("certificates_panel")



    )
)

async def test_detail(callback: CallbackQuery):

    test_id = callback.data.split("_")[-1]

    tests = await get_all_tests()

    test = next(
        (t for t in tests if str(t[0]) == str(test_id)),
        None
    )

    if not test:

        await callback.answer(
            "❌ Topilmadi",
            show_alert=True
        )

        return

    status = (
        "✅ Aktiv"
        if len(test) > 4 and test[4] == 1
        else "⛔ Yopiq"
    )

    text = (
        f"📖 {test[1]}\n"
        f"🔑 Kod: {test[2]}\n"
        f"📌 {status}"
    )

    await callback.message.edit_text(
        text,
        reply_markup=test_detail_keyboard(test_id)
    )

    await callback.answer()


# =========================
# DELETE TEST
# =========================
@router.callback_query(
    lambda c: c.data.startswith("test_delete_")
)
async def delete_test_cb(callback: CallbackQuery):

    test_id = callback.data.split("_")[-1]

    await delete_test(test_id)

    await callback.message.edit_text(
        "🗑 Test o‘chirildi"
    )

    await callback.answer()


# =========================
# ACTIVATE TEST
# =========================
@router.callback_query(
    lambda c: c.data.startswith("test_activate_")
)
async def activate_cb(callback: CallbackQuery):

    test_id = callback.data.split("_")[-1]

    await activate_test(test_id)

    await callback.message.answer(
        "✅ Test aktiv qilindi"
    )

    await callback.answer()


# =========================
# DEACTIVATE TEST
# =========================
@router.callback_query(
    lambda c: c.data.startswith("test_deactivate_")
)
async def deactivate_cb(callback: CallbackQuery):

    test_id = callback.data.split("_")[-1]

    await deactivate_test(test_id)

    await callback.message.answer(
        "⛔ Test yopildi"
    )

    await callback.answer()


# =========================
# TEST RESULTS
# =========================
@router.callback_query(
    lambda c: c.data.startswith("test_results_")
)
async def test_results_cb(callback: CallbackQuery):

    test_id = callback.data.split("_")[-1]

    results = await get_test_results(test_id)

    if not results:

        await callback.message.answer(
            "❌ Natija yo‘q"
        )

        return

    page = 1
    per_page = 20

    start = (page - 1) * per_page
    end = start + per_page

    page_results = results[start:end]

    total_pages = (
        len(results) + per_page - 1
    ) // per_page

    text = (
        f"🏆 NATIJALAR\n"
        f"📄 Page {page}/{total_pages}\n\n"
    )



    place = start + 1

    for r in page_results:
        minutes = r[1] // 60
        seconds = r[1] % 60


        time_text = (
            f"\n⏱ Vaqt: "
            f"{minutes} minut "
            f"{seconds} sekund"
        )

        text += (
            f"{place}) {r[2]}  "
            f" {r[3]}-maktab  "
            f" {r[4]}-sinf  "
            f"📊 {r[0]} ball  "
            f"⏱ {time_text} \n\n"

        )

        place += 1

    await callback.message.answer(
        text,
        reply_markup=results_pagination_keyboard(
            test_id,
            page,
            total_pages
        )
    )

    await callback.answer()


# =========================
# EDIT TEST
# =========================
@router.callback_query(
    lambda c: c.data.startswith("test_edit_")
)
async def edit_test(callback: CallbackQuery):

    test_id = callback.data.split("_")[-1]

    from aiogram.utils.keyboard import InlineKeyboardBuilder

    builder = InlineKeyboardBuilder()

    builder.button(
        text="📖 Test nomi",
        callback_data=f"edit_name_{test_id}"
    )

    builder.button(
        text="🔑 Javoblar",
        callback_data=f"edit_answers_{test_id}"
    )

    builder.adjust(1)

    await callback.message.answer(
        "✏️ Nimani o‘zgartirmoqchisiz?",
        reply_markup=builder.as_markup()
    )

    await callback.answer()


# =========================
# CHOOSE EDIT FIELD
# =========================
@router.callback_query(
    lambda c: (
        c.data.startswith("edit_name_")
        or c.data.startswith("edit_answers_")
    )
)
async def choose_field(
    callback: CallbackQuery,
    state: FSMContext
):

    parts = callback.data.split("_")

    field = f"{parts[0]}_{parts[1]}"
    test_id = parts[-1]

    await state.update_data(
        field=field,
        test_id=test_id
    )

    await callback.message.answer(
        "✍️ Yangi qiymatni yuboring:"
    )

    await state.set_state(
        EditTestState.waiting_value
    )

    await callback.answer()


# =========================
# SAVE EDIT
# =========================
@router.message(EditTestState.waiting_value)
async def save_edit(
    message: Message,
    state: FSMContext
):

    data = await state.get_data()

    test_id = data.get("test_id")
    field = data.get("field")

    if not test_id or not field:

        await message.answer(
            "❌ Edit session topilmadi"
        )

        await state.clear()
        return

    if field == "edit_answers":

        await edit_test_answers(
            test_id,
            message.text.lower()
        )

        await message.answer(
            "✅ Javoblar yangilandi"
        )


    elif field == "edit_name":

        await edit_test_name(

            test_id,

            message.text

        )

        await message.answer(

            "✅ Test nomi yangilandi"

        )

    await state.clear()


# =========================
# ADMIN HELP
# =========================
@router.callback_query(
    lambda c: c.data == "admin_help"
)
async def admin_help(callback: CallbackQuery):

    text = (
        "🛠 ADMIN BUYRUQLARI\n\n"

        "➕ Test yaratish:\n"
        "/createtest\n\n"

        "📚 Barcha testlar:\n"
        "/tests\n\n"

        "🏆 Test natijalari:\n"
        "/results TEST_ID\n\n"

        "✏️ Javoblarni edit qilish:\n"
        "/editanswers TEST_ID YANGI_JAVOB\n\n"

        "🗑 Test o‘chirish:\n"
        "/deletetest TEST_ID\n\n"

        "⛔ Testni yopish:\n"
        "/deactivate TEST_ID\n\n"

        "✅ Testni ochish:\n"
        "/activate TEST_ID\n\n"

        "🛠 Admin panel:\n"
        "/admin"
    )

    await callback.message.answer(text)

    await callback.answer()

@router.callback_query(
    lambda c: c.data.startswith("results_page_")
)
async def results_page(callback: CallbackQuery):

    parts = callback.data.split("_")

    test_id = parts[2]
    page = int(parts[3])

    results = await get_test_results(test_id)

    per_page = 20

    start = (page - 1) * per_page
    end = start + per_page

    page_results = results[start:end]

    total_pages = (
        len(results) + per_page - 1
    ) // per_page

    text = (
        f"🏆 NATIJALAR\n"
        f"📄 Page {page}/{total_pages}\n\n"
    )

    place = start + 1

    for r in page_results:

        text += (
            f"{place}) {r[2]}\n"
            f"📊 {r[0]} ball\n"
            f"⏱ {r[1]} sek\n\n"
        )

        place += 1

    await callback.message.edit_text(
        text,
        reply_markup=results_pagination_keyboard(
            test_id,
            page,
            total_pages
        )
    )

    await callback.answer()

@router.callback_query(
    lambda c: c.data == "ignore"
)
async def ignore(callback: CallbackQuery):

    await callback.answer()

###################################
#SET TIME
###################################
@router.callback_query(lambda c: c.data.startswith("test_time_"))
async def set_time(callback: CallbackQuery, state: FSMContext):

    test_id = callback.data.split("_")[-1]

    await state.clear()

    await state.update_data(test_id=test_id)

    await callback.message.answer(
        "⏰ START vaqtni kiriting:\nFormat: YYYY-MM-DD HH:MM"

    )

    await state.set_state(SetTimeState.waiting_for_start)

    await callback.answer()


@router.message(SetTimeState.waiting_for_start)
async def start_time(message: Message, state: FSMContext):

    try:
        start_dt = parse_datetime(message.text)
    except ValueError:
        await message.answer(
            "❌ Noto‘g‘ri format!\n\n"
            "To‘g‘ri format:\n"
            "YYYY-MM-DD HH:MM\n\n"
            "Misol: 2026-05-11 14:30"
        )
        return
    if start_dt < datetime.datetime.now():
        await message.answer("❌ Start vaqt o‘tgan bo‘lishi mumkin emas!")
        return

    await state.update_data(start_time=start_dt)

    await message.answer(
        "⏰ END vaqtni kiriting:\nFormat: YYYY-MM-DD HH:MM"
    )

    await state.set_state(SetTimeState.waiting_for_end)


@router.message(SetTimeState.waiting_for_end)
async def end_time(message: Message, state: FSMContext):

    data = await state.get_data()

    test_id = data.get("test_id")
    start_time = data.get("start_time")

    if not test_id or not start_time:
        await message.answer("❌ Session yo‘q, qaytadan urinib ko‘ring")
        await state.clear()
        return

    try:
        end_dt = parse_datetime(message.text)
    except ValueError:
        await message.answer(
            "❌ Noto‘g‘ri format!\n"
            "YYYY-MM-DD HH:MM\n"
            "Misol: 2026-05-11 16:00"
        )
        return

    # 🔥 LOGIC CHECK
    if end_dt <= start_time:
        await message.answer(
            "❌ END vaqt START vaqtdan katta bo‘lishi kerak!"
        )
        return

    await set_test_time(
        test_id,
        start_time.strftime("%Y-%m-%d %H:%M"),
        end_dt.strftime("%Y-%m-%d %H:%M")
    )

    await message.answer("✅ Vaqt muvaffaqiyatli o‘rnatildi",
                         reply_markup=back_keyboard(),)

    await state.clear()

@router.message(lambda message: message.text == "⬅️ Orqaga")
async def back_handler(
    message: Message,
    state: FSMContext
):

    await state.clear()

    await message.answer(
        "🛠 ADMIN PANEL",
        reply_markup=admin_menu_keyboard()
    )
@router.callback_query(
    lambda c: c.data.startswith("test_resultmsg_")
)
async def result_message(callback: CallbackQuery, state: FSMContext):

    test_id = callback.data.split("_")[-1]

    await state.update_data(test_id=test_id)

    await callback.message.answer(
        "📢 Yuboriladigan xabarni kiriting:"
    )

    await state.set_state(
        ResultMessageState.waiting_for_text
    )

    await callback.answer()

@router.message(ResultMessageState.waiting_for_text)
async def save_result_message(
    message: Message,
    state: FSMContext
):

    data = await state.get_data()

    await set_result_message(
        data["test_id"],
        message.text
    )

    await message.answer(
        "✅ Result message saqlandi"
    )

    await state.clear()


@router.callback_query(
    lambda c: c.data.startswith("test_removemsg_")
)
async def remove_message(callback: CallbackQuery):

    test_id = callback.data.split("_")[-1]

    await remove_result_message(test_id)

    await callback.message.answer(
        "✅ Result message o‘chirildi"
    )

    await callback.answer()


@router.callback_query(
    lambda c: c.data == "admin_broadcast"
)
async def start_broadcast(
    callback: CallbackQuery,
    state: FSMContext
):

    await callback.message.answer(
        "📢 Broadcast mode yoqildi\n\n"
        "Endi nima yuborsangiz ham userlarga ketadi.\n"
        "/cancel - to‘xtatish"
    )

    await state.set_state(
        BroadcastState.broadcast_mode
    )

    await callback.answer()


@router.message(Command("cancel"))
async def cancel_broadcast(
    message: Message,
    state: FSMContext
):

    await state.clear()

    await message.answer(
        "⛔ Broadcast mode o‘chirildi"
    )



@router.message(
    BroadcastState.broadcast_mode
)
async def broadcast_handler(
    message: Message,
    state: FSMContext
):

    users = await get_all_users()

    success = 0
    failed = 0

    for user in users:

        user_id = user[0]

        try:

            # TEXT
            if message.text:

                await message.bot.send_message(
                    chat_id=user_id,
                    text=message.text
                )

            # PHOTO
            elif message.photo:

                await message.bot.send_photo(
                    chat_id=user_id,
                    photo=message.photo[-1].file_id,
                    caption=message.caption or ""
                )

            # VIDEO
            elif message.video:

                await message.bot.send_video(
                    chat_id=user_id,
                    video=message.video.file_id,
                    caption=message.caption or ""
                )

            # DOCUMENT
            elif message.document:

                await message.bot.send_document(
                    chat_id=user_id,
                    document=message.document.file_id,
                    caption=message.caption or ""
                )

            success += 1

        except Exception:
            failed += 1

    await message.answer(
        f"✅ Broadcast tugadi\n\n"
        f"👤 Success: {success}\n"
        f"❌ Failed: {failed}"
    )

    await state.clear()


# =========================
# EXPORT EXCEL
# =========================
@router.callback_query(lambda c: c.data.startswith("excel_"))
async def export_excel(callback: CallbackQuery):

    test_id = callback.data.split("_")[-1]

    # =========================
    # TEST INFO
    # =========================
    test = await get_test_by_id(test_id)

    if not test:
        await callback.message.answer("❌ Test topilmadi")
        return

    results = await get_test_results_for_excel(test_id)

    if not results:
        await callback.message.answer("❌ Natijalar mavjud emas")
        return

    test_name = test[1]
    test_code = test[2]
    answers = test[3]

    total_questions = len([x for x in answers if x.isalpha()])

    # =========================
    # SORT (OLIMPIADA LEVEL)
    # =========================
    sorted_results = sorted(
        results,
        key=lambda x: (-x[3], x[4])  # score DESC, time ASC
    )

    # =========================
    # WORKBOOK
    # =========================
    wb = Workbook()
    ws = wb.active
    ws.title = "Natijalar"

    # =========================
    # STYLES
    # =========================
    bold_font = Font(bold=True, size=12)
    header_font = Font(bold=True, color="FFFFFF")

    center = Alignment(horizontal="center", vertical="center")

    gray_fill = PatternFill(
        start_color="808080",
        end_color="808080",
        fill_type="solid"
    )

    thin = Side(style="thin")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    # =========================
    # TOP INFO
    # =========================
    ws["A1"] = "EFFECT ACADEMY - Natijalar"
    ws["A2"] = f"Test nomi: {test_name}"
    ws["A3"] = f"Test kodi: {test_code}"
    ws["A4"] = f"Savollar soni: {total_questions}"

    for cell in ["A1", "A2", "A3", "A4"]:
        ws[cell].font = bold_font

    # =========================
    # HEADER
    # =========================
    headers = [
        "O'rin",
        "Ism Familiya",
        "Maktab",
        "Sinf",
        "Natija",
        "Foiz",
        "Vaqt"
    ]

    start_row = 6

    for col, header in enumerate(headers, start=1):
        cell = ws.cell(row=start_row, column=col)
        cell.value = header
        cell.font = header_font
        cell.fill = gray_fill
        cell.alignment = center
        cell.border = border

    # =========================
    # DATA
    # =========================
    for index, result in enumerate(sorted_results, start=1):

        fullname = result[0]
        school = result[1]
        grade = result[2]
        score = result[3]
        spent_time = result[4]

        percent = int((score / total_questions) * 100)

        minutes = spent_time // 60
        seconds = spent_time % 60

        time_text = f"{minutes} min {seconds} sek"

        row = start_row + index

        values = [
            index,
            fullname,
            school,
            grade,
            score,
            f"{percent}%",
            time_text
        ]

        for col, value in enumerate(values, start=1):
            cell = ws.cell(row=row, column=col)
            cell.value = value
            cell.alignment = center
            cell.border = border

    # =========================
    # COLUMN WIDTH
    # =========================
    ws.column_dimensions["A"].width = 10
    ws.column_dimensions["B"].width = 30
    ws.column_dimensions["C"].width = 25
    ws.column_dimensions["D"].width = 10
    ws.column_dimensions["E"].width = 15
    ws.column_dimensions["F"].width = 10
    ws.column_dimensions["G"].width = 20

    # =========================
    # TO‘G‘RI JAVOBLAR
    # =========================
    end_row = start_row + len(sorted_results) + 2

    ws[f"A{end_row}"] = "To‘g‘ri javoblar:"
    ws[f"A{end_row}"].font = bold_font

    answer_list = [x for x in answers if x.isalpha()]

    formatted_answers = [
        f"{i}. {ans}"
        for i, ans in enumerate(answer_list, start=1)
    ]

    ws[f"A{end_row + 1}"] = " | ".join(formatted_answers)

    # =========================
    # FOOTER
    # =========================
    ws[f"A{end_row + 3}"] = "Testda qatnashganlarga rahmat 😊"
    ws[f"A{end_row + 3}"].font = bold_font

    # =========================
    # SAVE FILE
    # =========================
    file_name = f"test_{test_id}_results.xlsx"
    wb.save(file_name)

    # =========================
    # SEND FILE
    # =========================
    document = FSInputFile(file_name)

    await callback.message.answer_document(
        document=document,
        caption="📊 Olimpiada natijalari Excel"
    )

    await callback.answer()

    os.remove(file_name)




# =====================================
# WATERMARK FUNCTION
# =====================================
def add_watermark(text):

    def draw(canvas, doc):

        canvas.saveState()

        canvas.setFont(
            "Helvetica",
            28
        )

        canvas.setFillGray(0.93)

        width, height = A4

        # repeated watermark
        for x in range(-200, 800, 250):

            for y in range(-100, 1000, 180):

                canvas.saveState()

                canvas.translate(x, y)

                canvas.rotate(45)

                canvas.drawString(
                    0,
                    0,
                    text
                )

                canvas.restoreState()

        canvas.restoreState()

    return draw


# =====================================
# EXPORT PDF
# =====================================
@router.callback_query(lambda c: c.data.startswith("pdf_"))
async def export_pdf(callback: CallbackQuery):

    test_id = callback.data.split("_")[-1]

    # =========================
    # TEST
    # =========================
    test = await get_test_by_id(test_id)

    if not test:
        await callback.message.answer("❌ Test topilmadi")
        return

    results = await get_test_results_for_excel(test_id)

    if not results:
        await callback.message.answer("❌ Natijalar yo‘q")
        return

    test_name = test[1]
    test_code = test[2]
    answers = test[3]

    total_questions = len([x for x in answers if x.isalpha()])

    # =========================
    # OLIMPIADA RANKING (IMPORTANT)
    # =========================
    sorted_results = sorted(
        results,
        key=lambda x: (-x[3], x[4])  # score DESC, time ASC
    )

    # =========================
    # PDF FILE
    # =========================
    file_name = f"test_{test_id}.pdf"

    doc = SimpleDocTemplate(
        file_name,
        pagesize=A4,
        rightMargin=25,
        leftMargin=25,
        topMargin=25,
        bottomMargin=25
    )

    styles = getSampleStyleSheet()
    elements = []

    # =========================
    # TITLE
    # =========================
    elements.append(Paragraph("TEST NATIJALARI", styles["Title"]))
    elements.append(Spacer(1, 12))

    # =========================
    # INFO
    # =========================
    info = [
        f"<b>Yaxshi natijalar sari birgalikda intilamiz! EFFECT ACADEMY.</b>",
        f"<b>Test nomi:</b> {test_name}",
        f"<b>Test kodi:</b> {test_code}",
        f"<b>Savollar soni:</b> {total_questions}"
    ]

    for i in info:
        elements.append(Paragraph(i, styles["BodyText"]))

    elements.append(Spacer(1, 15))

    # =========================
    # TABLE HEADER (FIXED)
    # =========================
    data = [[
        "O'rin",
        "Ism Familiya",
        "Maktab",
        "Sinf",
        "Ball",
        "Foiz",
        "Vaqt"
    ]]

    # =========================
    # DATA
    # =========================
    for index, result in enumerate(sorted_results, start=1):

        fullname = result[0]
        school = result[1]
        grade = result[2]
        score = result[3]
        spent_time = result[4]

        percent = int((score / total_questions) * 100)

        minutes = spent_time // 60
        seconds = spent_time % 60

        time_text = f"{minutes} min {seconds} sek"

        data.append([
            str(index),        # 🏆 OLIMPIADA RANK
            fullname,
            school,
            grade,
            str(score),
            f"{percent}%",
            time_text
        ])

    # =========================
    # TABLE
    # =========================
    table = Table(data, colWidths=[40, 150, 110, 50, 50, 50, 70])

    table.setStyle(TableStyle([

        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#4F81BD")),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('BACKGROUND', (0, 1), (-1, -1), None),

    ]))

    elements.append(table)
    elements.append(Spacer(1, 15))

    # =========================
    # ANSWERS (CLEAN FORMAT)
    # =========================
    answer_list = [x for x in answers if x.isalpha()]

    formatted_answers = [
        f"{i}. {ans}"
        for i, ans in enumerate(answer_list, start=1)
    ]

    elements.append(
        Paragraph(
            "<b>To‘g‘ri javoblar:</b>",
            styles["BodyText"]
        )
    )

    elements.append(
        Paragraph(
            " | ".join(formatted_answers),
            styles["BodyText"]
        )
    )

    # =========================
    # WATERMARK
    # =========================
    watermark_text = await get_global_watermark()

    if watermark_text:
        watermark = add_watermark(watermark_text)
        doc.build(elements, onFirstPage=watermark, onLaterPages=watermark)
    else:
        doc.build(elements)

    # =========================
    # SEND
    # =========================
    document = FSInputFile(file_name)

    await callback.message.answer_document(
        document=document,
        caption="📄 Olimpiada PDF natijalar"
    )

    await callback.answer()

    os.remove(file_name)
# =====================================
# ADD WATERMARK
# =====================================
@router.callback_query(
    lambda c: c.data == "add_watermark"
)
async def add_watermark_callback(
    callback: CallbackQuery,
    state: FSMContext
):

    await state.set_state(
        WatermarkState.waiting_for_text
    )

    await callback.message.answer(

        "✍️ Watermark text yuboring\n\n"

        "Masalan:\n"
        "ONLINE TEST"

    )

    await callback.answer()


# =====================================
# SAVE WATERMARK
# =====================================
@router.message(
    WatermarkState.waiting_for_text
)
async def save_watermark(
    message: Message,
    state: FSMContext
):

    text = message.text.strip()

    await set_global_watermark(text)

    await message.answer(

        f"✅ Watermark saqlandi\n\n"
        f"📝 {text}"

    )

    await state.clear()


# =====================================
# REMOVE WATERMARK
# =====================================
@router.callback_query(
    lambda c: c.data == "remove_watermark"
)
async def remove_watermark_callback(
    callback: CallbackQuery
):

    await remove_global_watermark()

    await callback.message.answer(
        "✅ Watermark o‘chirildi"
    )

    await callback.answer()


# =========================
# OPEN CERTIFICATES PANEL
# =========================
@router.callback_query(F.data == "certificates_panel")
async def certificates_panel(callback: CallbackQuery):

    await callback.message.edit_text(
        "🏆 Sertifikatlar paneli",
        reply_markup=certificates_panel_keyboard()
    )

    await callback.answer()


# =========================
# BACK TO ADMIN MENU
# =========================
@router.callback_query(
    lambda c: c.data == "back_admin_menu"
)
async def back_admin_menu(
    callback: CallbackQuery
):

    await callback.message.edit_text(

        "🔧 Admin panel",

        reply_markup=admin_menu_keyboard()

    )

    await callback.answer()

# =========================
# SHOW ALL CERTIFICATES
# =========================
@router.callback_query(F.data == "all_certificates")
async def all_certificates(callback: CallbackQuery):

    certificates = await get_all_certificates()

    if not certificates:
        await callback.message.edit_text(
            "❌ Sertifikatlar yo‘q",
            reply_markup=certificates_panel_keyboard()
        )
        return

    text = "🏆 Barcha sertifikatlar:\n\n"

    for cert in certificates:

        cert_id = cert[0]
        title = cert[1]
        min_percent = cert[3]

        tests = await get_certificate_tests(cert_id)

        if tests:
            test_text = ", ".join([f"{t[0]} - {t[1]}" for t in tests])
        else:
            test_text = "Test yo‘q"

        text += (
            f"🆔 ID: {cert_id}\n"
            f"📄 {title}\n"
            f"🎯 {min_percent}%\n"
            f"📚 {test_text}\n\n"
        )

    await callback.message.edit_text(
        text,
        reply_markup=certificates_panel_keyboard()
    )

    await callback.answer()


# =========================
# ADD CERTIFICATE
# =========================
# =========================
# START ADD CERTIFICATE
# =========================
@router.callback_query(F.data == "add_certificate")
async def add_certificate_start(
    callback: CallbackQuery,
    state: FSMContext
):


    text = "\n✍️ Sertifikat nomini yuboring:"

    await state.set_state(
        CertificateState.title
    )

    await callback.message.answer(text)

    await callback.answer()


# =========================
# CERTIFICATE TITLE
# =========================
@router.message(CertificateState.title)
async def cert_title(
    message: Message,
    state: FSMContext
):

    await state.update_data(
        title=message.text
    )

    await state.set_state(
        CertificateState.text
    )

    await message.answer(

        "📝 Sertifikat matnini yuboring\n\n"

        "Masalan:\n"
        "Ushbu sertifikat muvaffaqiyatli "
        "qatnashgani uchun beriladi"

    )


# =========================
# CERTIFICATE TEXT
# =========================
@router.message(CertificateState.text)
async def cert_text(
    message: Message,
    state: FSMContext
):

    await state.update_data(
        text=message.text
    )

    await state.set_state(
        CertificateState.percent
    )

    await message.answer(

        "🎯 Minimal foizni yuboring\n\n"
        "Masalan: 70"

    )


# =========================
# CERTIFICATE PERCENT
# =========================
@router.message(CertificateState.percent)
async def cert_percent(
    message: Message,
    state: FSMContext
):

    if not message.text.isdigit():

        await message.answer(
            "❌ Faqat son yuboring"
        )

        return

    await state.update_data(
        percent=int(message.text)
    )

    await state.set_state(
        CertificateState.template
    )

    await message.answer(

        "🖼 Sertifikat uchun rasm yuboring\n\n"

        "⚠️ PNG yoki JPG formatda"

    )


# =========================
# CERTIFICATE TEMPLATE
# =========================
@router.message(
    CertificateState.template,
    F.photo
)
async def cert_template(
    message: Message,
    state: FSMContext
):

    photo = message.photo[-1]

    file_id = photo.file_id

    await state.update_data(
        template=file_id
    )

    await state.set_state(
        CertificateState.tests
    )

    tests = await get_all_tests()

    text = (
        "🏆 Sertifikat yaratish\n\n"
        "📚 Testlar:\n\n"
    )

    if tests:

        for t in tests:
            text += f"🆔 {t[0]} - {t[1]}\n"

    else:

        text += "❌ Testlar mavjud emas\n"

    text += "\n\n📚 Test ID larini yuboring\n\n Masalan:\n 1,2,5\n\n Agar hozir biriktirmasangiz:\n skip"

    await message.answer(text)


# =========================
# CERTIFICATE TESTS
# =========================
@router.message(CertificateState.tests)
async def cert_tests(
    message: Message,
    state: FSMContext
):

    data = await state.get_data()

    title = data["title"]

    cert_text = data["text"]

    percent = data["percent"]

    template = data["template"]

    # =========================
    # CREATE CERTIFICATE
    # =========================
    certificate_id = await add_certificate(

        title,
        cert_text,
        percent,
        template

    )

    # =========================
    # CONNECT TESTS
    # =========================
    if message.text.lower() != "skip":

        test_ids = [

            int(x.strip())

            for x in message.text.split(",")

            if x.strip().isdigit()

        ]

        for test_id in test_ids:

            await connect_certificate_to_test(

                certificate_id,
                test_id

            )

    await message.answer(
        "✅ Sertifikat yaratildi"
    )

    await state.clear()

