from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder


#paginator
def results_pagination_keyboard(
    test_id,
    page,
    total_pages
):

    builder = InlineKeyboardBuilder()

    if page > 1:

        builder.button(
            text="⬅️",
            callback_data=f"results_page_{test_id}_{page-1}"
        )

    builder.button(
        text=f"{page}/{total_pages}",
        callback_data="ignore"
    )

    if page < total_pages:

        builder.button(
            text="➡️",
            callback_data=f"results_page_{test_id}_{page+1}"
        )

    builder.adjust(3)

    return builder.as_markup()


# ADMIN MENU
def admin_menu_keyboard():

    builder = InlineKeyboardBuilder()

    builder.button(
        text="📚 Testlar",
        callback_data="admin_tests"
    )

    builder.button(
        text="➕ Test yaratish",
        callback_data="admin_create_test"
    )

    builder.button(
        text="📊 Natijalar",
        callback_data="admin_results"
    )

    builder.button(
        text="✏️ Javob edit",
        callback_data="admin_edit"
    )

    builder.button(
        text="⛔ Deactivate",
        callback_data="admin_deactivate"
    )

    builder.button(
        text="✅ Activate",
        callback_data="admin_activate"
    )

    builder.button(
        text="🗑 Delete",
        callback_data="admin_delete"
    )

    builder.button(
        text="➕ Watermark qo‘shish",
        callback_data="add_watermark"
    )

    builder.button(
        text="❌ Watermark o‘chirish",
        callback_data="remove_watermark"
    )

    builder.button(
        text="🏆 Sertifikatlar",
        callback_data="certificates_panel"
    )

    builder.button(
        text="❓ Help",
        callback_data="admin_help"
    )

    builder.button(text="📢 Reklama yuborish", callback_data="admin_broadcast")

    builder.adjust(2)

    return builder.as_markup()




def admin_tests_keyboard(tests):
    builder = InlineKeyboardBuilder()

    for test in tests:

        status = "✅" if test[4] == 1 else "⛔"

        builder.button(
            text=f"{status} {test[1]}",
            callback_data=f"test_{test[0]}"
        )

    builder.adjust(1)
    return builder.as_markup()


# TEST DETAIL KEYBOARD

def test_detail_keyboard(test_id):

    builder = InlineKeyboardBuilder()

    builder.button(
        text="📊 Results",
        callback_data=f"test_results_{test_id}"
    )

    builder.button(
        text="✏️ Edit",
        callback_data=f"test_edit_{test_id}"
    )

    builder.button(
        text="⏰ Set Time",
        callback_data=f"test_time_{test_id}"

    )

    builder.button(
        text="🗑 Delete",
        callback_data=f"test_delete_{test_id}"
    )

    builder.button(
        text="🔒 Deactivate",
        callback_data=f"test_deactivate_{test_id}"
    )

    builder.button(
        text="🔓 Activate",
        callback_data=f"test_activate_{test_id}"
    )

    builder.button(
        text="📢 Ad Message",
        callback_data=f"test_resultmsg_{test_id}"
    )

    builder.button(
        text="🗑 Remove Ad Message",
        callback_data=f"test_removemsg_{test_id}"
    )

    builder.button(
        text="📥 Excel",
        callback_data=f"excel_{test_id}"
    )

    builder.button(
        text="📄 PDF",
        callback_data=f"pdf_{test_id}"
    )
    
    builder.button(
        text="⬅️ Orqaga",
        callback_data="admin_tests"
    )

    builder.adjust(2)
    return builder.as_markup()


def back_keyboard():

    reply_markup = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="⬅️ Orqaga")]
        ],
        resize_keyboard=True
    )

    return reply_markup

# =========================
# CERTIFICATES PANEL
# =========================
def certificates_panel_keyboard():

    builder = InlineKeyboardBuilder()

    builder.button(
        text="📋 Sertifikatlar",
        callback_data="all_certificates"
    )

    builder.button(
        text="➕ Sertifikat qo‘shish",
        callback_data="add_certificate"
    )

    builder.button(
        text="⬅️ Orqaga",
        callback_data="back_admin_menu"
    )

    builder.adjust(1)

    return builder.as_markup()