import asyncio
import logging
import sys
from os import getenv

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import Command
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, KeyboardButton, ReplyKeyboardRemove
from aiogram.utils.keyboard import ReplyKeyboardBuilder
from dotenv import load_dotenv

from aiogram.utils.i18n import I18n, gettext as _, SimpleI18nMiddleware


# ================= ENV =================
load_dotenv()
TOKEN = getenv("BOT_TOKEN")

if not TOKEN:
    raise RuntimeError("BOT_TOKEN topilmadi (.env faylni tekshir)")


# ================= DISPATCHER =================
dp = Dispatcher()


# ================= STATES =================
class Register(StatesGroup):
    language = State()
    full_name = State()
    phone = State()


# ================= KEYBOARDS =================
def language_keyboard():
    kb = ReplyKeyboardBuilder()
    kb.add(
        KeyboardButton(text="🇺🇿 O‘zbek"),
        KeyboardButton(text="🇷🇺 Русский"),
        KeyboardButton(text="🇬🇧 English"),
    )
    kb.adjust(2)
    return kb.as_markup(resize_keyboard=True)


def phone_keyboard():
    kb = ReplyKeyboardBuilder()
    kb.add(
        KeyboardButton(
            text=_("📞 Telefon raqamni yuborish"),
            request_contact=True
        )
    )
    return kb.as_markup(resize_keyboard=True)


# ================= HANDLERS =================
@dp.message(Command("start"))
async def start_handler(message: Message, state: FSMContext):
    await message.answer(
        "Tilni tanlang 👇\nВыберите язык 👇\nChoose language 👇",
        reply_markup=language_keyboard()
    )
    await state.set_state(Register.language)


@dp.message(Register.language)
async def language_handler(message: Message, state: FSMContext, i18n: I18n):
    if message.text == "🇺🇿 O‘zbek":
        i18n.locale = "uz"
    elif message.text == "🇷🇺 Русский":
        i18n.locale = "ru"
    elif message.text == "🇬🇧 English":
        i18n.locale = "en"
    else:
        await message.answer("Iltimos, tugma orqali tanlang")
        return

    await message.answer(_("Ismingizni kiriting"), reply_markup=ReplyKeyboardRemove())
    await state.set_state(Register.full_name)


@dp.message(Register.full_name)
async def name_handler(message: Message, state: FSMContext):
    await state.update_data(full_name=message.text)

    await message.answer(
        _("Telefon raqamingizni yuboring 👇"),
        reply_markup=phone_keyboard()
    )
    await state.set_state(Register.phone)


@dp.message(Register.phone)
async def phone_handler(message: Message, state: FSMContext):
    if not message.contact:
        await message.answer(_("❗ Tugma orqali yuboring"))
        return

    data = await state.get_data()

    await message.answer(
        _("✅ Ro‘yxatdan o‘tildi!\n\n"
          "👤 Ism: {name}\n"
          "📞 Telefon: {phone}").format(
            name=data["full_name"],
            phone=message.contact.phone_number
        ),
        reply_markup=ReplyKeyboardRemove()
    )

    await state.clear()


# ================= MAIN =================
async def main():
    i18n = I18n(
        path="locales",
        default_locale="uz",
        domain="messages"
    )

    # ❗ FAQAT SHU MIDDLEWARE
    dp.message.middleware(SimpleI18nMiddleware(i18n))

    bot = Bot(
        token=TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )

    await dp.start_polling(bot)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, stream=sys.stdout)
    asyncio.run(main())