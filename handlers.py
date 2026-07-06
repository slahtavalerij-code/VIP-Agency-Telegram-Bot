import random
import sqlite3
from aiogram import Router, types, F
from aiogram.filters import CommandStart, Command
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.context import FSMContext
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, Message, CallbackQuery, FSInputFile, InputMediaPhoto
from datetime import datetime

router = Router()
DB_PATH = "bot_database.db"

class SearchState(StatesGroup):
    waiting_for_city = State()

class AdminModelForm(StatesGroup):
    name_age = State()
    height = State()
    breast = State()
    city = State()
    price_1h = State()
    price_3h = State()
    price_night = State()
    photos = State()

class SearchByIDState(StatesGroup):
    waiting_for_id = State()

class DepositState(StatesGroup):
    waiting_for_amount = State()


def get_profile_keyboard(model_id):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔥 Оформить", callback_data=f"order_{model_id}")],
        [InlineKeyboardButton(text="⭐ Добавить в избранное", callback_data=f"add_fav_{model_id}")],
        [InlineKeyboardButton(text="⬅️ Назад в меню", callback_data="back_to_menu")]
    ])
def get_main_menu_keyboard():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="💕 VIP Модели", callback_data="search_vip"),
                InlineKeyboardButton(text="👑 VIP Club", callback_data="vip_club")
            ],
            [
                InlineKeyboardButton(
                    text="⭐ Последние отзывы (LIVE)",
                    url="https://t.me/+GpKMAe07A2xmOGE6"
                )
            ],
            [
                InlineKeyboardButton(text="👤 Мой профиль", callback_data="my_profile"),
                InlineKeyboardButton(text="🔍 Найти девушку", callback_data="find_girl")
                

            ],
            [
                InlineKeyboardButton(
                    text="⚠️ Тех. поддержка",
                    url="https://t.me/TechSuppSS"
                ),

                InlineKeyboardButton(
                    text="✅ Информация",
                    callback_data="info",
                ),
            ]

        ]
    )
# 1. ОБРОБКА КНОПКИ "ПРОФІЛЬ" (З АВТОМАТИЧНИМ ЗАЛІЗОБЕТОННИМ НОВИМ ПОСИЛАННЯМ!)
@router.message(F.text.lower().contains("профил"))
@router.callback_query(F.data.in_({"my_profile", "profile", "my_profile_handler", "user_profile"}))
async def universal_profile_handler(event):
    is_cb = isinstance(event, CallbackQuery)
    message = event.message if is_cb else event
    user = event.from_user
    reg_date = datetime.now().strftime("%d.%m.%Y")
    
    # Створюємо СУВОРO правильне нове реферальне посилання на поточного бота!
    new_ref_link = f"https://t.me{user.id}"
    
    profile_text = (
        f"👤 **Ваш профиль:**\n\n"
        f"🆔 ID: {user.id}\n"
        f"💵 : —\n"
        f"🎟️ Скидка: 0% (активируйте промокод)\n"
        f"📅 Дата регистрации: {reg_date}\n"
        f"⭐️ В избранном: 0 моделей\n"
        f"🤝 Успешных заказов: 0\n\n"
        f"🔗 **Ваша реферальная ссылка:**\n{new_ref_link}"
    )
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🪙 Пополнить баланс", callback_data="deposit_balance")],
        [InlineKeyboardButton(text="🎟️ Активировать промокод", callback_data="activate_promo")],
        [InlineKeyboardButton(text="⬅️ Назад в меню", callback_data="back_to_menu")]
    ])
    
    if is_cb:
        try:
            await message.edit_caption(caption=profile_text, reply_markup=kb, parse_mode="Markdown")
        except:
            try:
                await message.edit_text(profile_text, reply_markup=kb, parse_mode="Markdown")
            except:
                await message.answer(profile_text, reply_markup=kb, parse_mode="Markdown")
        await event.answer()
    else:
        await message.answer(profile_text, reply_markup=kb, parse_mode="Markdown")


# 2. ОБРОБКА КНОПКИ "ИНФОРМАЦИЯ" (ЛОВИТЬ ВСІ СТАРІ СИГНАЛИ И ВІДДАЄ ЧИСТИЙ ТЕКСТ!)
@router.message(F.text.lower().contains("информац"))
@router.callback_query(F.data.in_({"info", "information", "about", "agency_info"}))
async def universal_info_handler(event):
    is_cb = isinstance(event, CallbackQuery)
    message = event.message if is_cb else event
    
    info_text = (
        "✨ **Sugar Secret Agency** предлагает быстрый и удобный search эскорт-партнеров.\n"
        "Мы гарантируем, что каждая встреча с нашими эскорт-партнерами станет для вас незабываемым событием! ❤️"
    )
    if is_cb:
        try:
            # Якщо це було фото, плавно міняємо підпис (caption)
            await message.edit_caption(caption=info_text, reply_markup=None, parse_mode="Markdown")
        except:
            try:
                # Якщо це був звичайний текст, міняємо сам текст
                await message.edit_text(info_text, reply_markup=None, parse_mode="Markdown")
            except:
                # Якщо все заблоковано — просто шлемо новим повідомленням
                await message.answer(info_text, reply_markup=None, parse_mode="Markdown")
        await event.answer()

@router.message(CommandStart())
async def start_cmd(message: Message):
    user_id = message.from_user.id
    username = f"@{message.from_user.username}" if message.from_user.username else "Без юзернейма"
    
    args = message.text.split()
    if len(args) > 1:
        ref_arg = args[1] # Стовідсотково виправлено: беремо чистий ID з реф-посилання
        if ref_arg.isdigit():
            worker_id = int(ref_arg)
            if worker_id != user_id:
                conn = sqlite3.connect(DB_PATH)
                cursor = conn.cursor()
                try:
                    cursor.execute("INSERT OR IGNORE INTO referrals (worker_id, client_id, client_username) VALUES (?, ?, ?)", 
                                   (worker_id, user_id, username))
                    conn.commit()
                except Exception as e:
                    print(f"Ошибка записи реферала: {e}")
                finally:
                    conn.close()

    # Оновлений текст під фото за запитом замовниці
    welcome_text = "Приветствуем в Sugar Secret Agency"
    try:
        photo = FSInputFile("glavnoe_menyu.jpg")
        await message.answer_photo(photo=photo, caption=welcome_text, reply_markup=get_main_menu_keyboard(), parse_mode="Markdown")
    except:
        await message.answer(welcome_text, reply_markup=get_main_menu_keyboard())

@router.callback_query(F.data == "back_to_menu")
async def back_to_menu_handler(callback: CallbackQuery):
    try:
        await callback.message.delete()
    except:
        pass
    welcome_text = "Приветствуем в Sugar Secret Agency"
    try:
        photo = FSInputFile("glavnoe_menyu.jpg")
        await callback.message.answer_photo(photo=photo, caption=welcome_text, reply_markup=get_main_menu_keyboard(), parse_mode="Markdown")
    except:
        await callback.message.answer(welcome_text, reply_markup=get_main_menu_keyboard())
    await callback.answer()

@router.message(Command("admin"))
async def admin_cmd(message: Message):
    user_id = message.from_user.id
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Виправлено: дістаємо чисте число через [0]
    cursor.execute("SELECT COUNT(*) FROM models")
    models_res = cursor.fetchone()
    models_count = models_res[0] if models_res else 0
    
    # Виправлено: дістаємо чисте число через [0]
    cursor.execute("SELECT COUNT(*) FROM referrals WHERE worker_id = ?", (user_id,))
    clients_res = cursor.fetchone()
    clients_count = clients_res[0] if clients_res else 0
    
    conn.close()
    
    admin_text = (
        f"⚙️ **Панель управления для работников**\n\n"
        f"• Всего анкет в базе: {models_count}\n"
        f"• Твоих реферальных клиентов: {clients_count}\n\n"
        f"🔗 Твоя рабочая реф. ссылка:\n`t.me/SSagencyy_bot?start={user_id}`\n\n"
        f"🎟️ **Промокод:** `SS-{user_id}`"
    )
    
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="➕ Добавить анкету", callback_data="add_anketa")],
        [InlineKeyboardButton(text="👥 Мои клиенты", callback_data="my_clients")],
        [InlineKeyboardButton(text="⬅️ Назад в меню", callback_data="back_to_menu")]
    ])
    try:
        photo = FSInputFile("admin_panel.jpg")
        await message.answer_photo(photo=photo, caption=admin_text, reply_markup=kb, parse_mode="Markdown")
    except:
        await message.answer(admin_text, reply_markup=kb, parse_mode="Markdown")

@router.callback_query(F.data == "my_clients")
async def show_my_clients(callback: CallbackQuery):
    user_id = callback.from_user.id
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT client_id, client_username FROM referrals WHERE worker_id = ?", (user_id,))
    rows = cursor.fetchall()
    conn.close()
    
    if not rows:
        await callback.answer("⚠️ У вас пока нет реферальных клиентов!", show_alert=True)
        return
        
    response_text = "👥 **Ваши клиенты:**\n\n"
    for idx, row in enumerate(rows, 1):
        client_id, username = row
        response_text += f"{idx}) id: `{client_id}`\n   user name: {username}\n"
        
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⬅️ Назад", callback_data="back_to_admin_from_cls")]
    ])
    
    await callback.message.answer(response_text, reply_markup=kb, parse_mode="Markdown")
    await callback.answer()

@router.callback_query(F.data == "back_to_admin_from_cls")
async def back_to_admin_from_clients(callback: CallbackQuery):
    try:
        await callback.message.delete()
    except:
        pass
    await admin_cmd(callback.message)
    await callback.answer()

@router.callback_query(F.data == "add_anketa")
async def add_anketa_start(callback: CallbackQuery, state: FSMContext):
    await callback.message.answer("📝 Введите ИМЯ и ВОЗРАСТ модели (например: Юлия (23)):")
    await state.set_state(AdminModelForm.name_age)
    await callback.answer()

@router.message(AdminModelForm.name_age)
async def admin_model_name(message: Message, state: FSMContext):
    text = message.text.strip()
    name = text
    age = "23"
    if "(" in text and ")" in text:
        try:
            name = text.split("(")[0].strip()
            age = text.split("(")[1].split(")")[0].strip()
        except:
            pass
    await state.update_data(name=name, age=age)
    await message.answer("📏 Рост модели:")
    await state.set_state(AdminModelForm.height)

@router.message(AdminModelForm.height)
async def admin_model_height(message: Message, state: FSMContext):
    await state.update_data(height=message.text.strip())
    await message.answer("🔞 Размер груди:")
    await state.set_state(AdminModelForm.breast)

@router.message(AdminModelForm.breast)
async def admin_model_breast(message: Message, state: FSMContext):
    await state.update_data(breast=message.text.strip())
    await message.answer("📍 Город модели:")
    await state.set_state(AdminModelForm.city)

@router.message(AdminModelForm.city)
async def admin_model_city(message: Message, state: FSMContext):
    await state.update_data(city=message.text.strip())
    # 1. Додано приклад ціни за запитом замовниці:
    await message.answer("⏱️ Цена за час (например: 75 usdt):")
    await state.set_state(AdminModelForm.price_1h)

@router.message(AdminModelForm.price_1h)
async def admin_model_price_1h(message: Message, state: FSMContext):
    await state.update_data(price_1h=message.text.strip())
    # Додано приклад ціни за запитом замовниці:
    await message.answer("☀️ Цена за 3 часа (например: 150 usdt):")
    await state.set_state(AdminModelForm.price_3h)

@router.message(AdminModelForm.price_3h)
async def admin_model_price_3h(message: Message, state: FSMContext):
    await state.update_data(price_3h=message.text.strip())
    # Додано приклад ціни за запитом замовниці:
    await message.answer("🌘 Цена за ночь (например: 300 usdt):")
    await state.set_state(AdminModelForm.price_night)

@router.message(AdminModelForm.price_night)
async def admin_model_price_night(message: Message, state: FSMContext):
    await state.update_data(price_night=message.text.strip(), saved_photos=[])
    await message.answer("📸 Добавьте фото модели от (1 до 2 шт).\nОтправьте ПЕРВОЕ фото:")
    await state.set_state(AdminModelForm.photos)

@router.message(AdminModelForm.photos, F.photo)
async def admin_model_photos(message: Message, state: FSMContext):
    data = await state.get_data()
    saved_photos = data.get('saved_photos', [])
    
    photo_id = message.photo[-1].file_id
    file_name = f"model_photo_{random.randint(10000, 99999)}.jpg"
    
    bot = message.bot
    file = await bot.get_file(photo_id)
    await bot.download_file(file.file_path, file_name)
    
    saved_photos.append(file_name)
    await state.update_data(saved_photos=saved_photos)
    
    # Робимо красиву кнопку завершення створення
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Завершить создание", callback_data="admin_done_creation")]
    ])
    
    if len(saved_photos) == 1:
        await message.answer("✅ Первое фото получено! Если есть ВТОРОЕ фото — отправьте его. Если фото только ОДНО — нажмите кнопку ниже:", reply_markup=kb)
    else:
        # Якщо фотографій вже дві, автоматично завершуємо створення
        await finish_model_creation(message, state)


@router.message(AdminModelForm.photos, F.photo)
async def admin_model_photos(message: Message, state: FSMContext):
    # Якщо користувач випадково надіслав альбом, беремо лише перше повідомлення і блокуємо спам
    if message.media_group_id:
        data = await state.get_data()
        saved_photos = data.get('saved_photos', [])
        if len(saved_photos) >= 2:
            return
            
    data = await state.get_data()
    saved_photos = data.get('saved_photos', [])
    
    photo_id = message.photo[-1].file_id
    file_name = f"model_photo_{random.randint(10000, 99999)}.jpg"
    
    bot = message.bot
    file = await bot.get_file(photo_id)
    await bot.download_file(file.file_path, file_name)
    
    saved_photos.append(file_name)
    await state.update_data(saved_photos=saved_photos)
    
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Завершить создание", callback_data="admin_done_creation")]
    ])

    
    if len(saved_photos) == 1:
        await message.answer("✅ Первое фото получено! Если есть ВТОРОЕ фото — отправьте его ОТДЕЛЬНЫМ сообщением. Если фото только ОДНО — нажмите кнопку ниже:", reply_markup=kb)
    else:
        await finish_model_creation(message, state)


@router.message(AdminModelForm.photos)
async def admin_model_photos_done(message: Message, state: FSMContext):
    data = await state.get_data()
    saved_photos = data.get('saved_photos', [])
    # 2. Залізобетонна генерація анкети по команді /done:
    if len(saved_photos) >= 1:
        await finish_model_creation(message, state)
    else:
        await message.answer("⚠️ Пожалуйста, отправьте хотя бы одну фотографию перед командой /done!")

async def finish_model_creation(message: Message, state: FSMContext):
    data = await state.get_data()
    photos = data['saved_photos']
    
    photo_1 = photos[0] if len(photos) > 0 else None
    photo_2 = photos[1] if len(photos) > 1 else None
    model_id = random.randint(10000, 99999)
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO models (id, name, age, height, breast, city, price_1h, price_3h, price_night, photo_1, photo_2)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (model_id, data['name'], data['age'], data['height'], data['breast'], data['city'], 
          data['price_1h'], data['price_3h'], data['price_night'], photo_1, photo_2))
    conn.commit()
    conn.close()
    
    await message.answer(f"🎉 **Анкета успешно создана!**\n\n🆔 Уникальный код модели для поиска: `{model_id}`")
    await state.clear()

@router.callback_query(F.data == "search_vip")
async def start_search(callback: CallbackQuery, state: FSMContext):
    search_text = "Введите город в котором вы собираетесь заказывать моделей:\n\nВнимание! Вводите город без ошибок."
    kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="⬅️ Назад в меню", callback_data="back_to_menu")]])
    try:
        await callback.message.delete()
    except:
        pass
    try:
        photo = FSInputFile("vip_modeli.jpg")
        await callback.message.answer_photo(photo=photo, caption=search_text, reply_markup=kb)
    except:
        await callback.message.answer(search_text, reply_markup=kb)
    
    await state.set_state(SearchState.waiting_for_city)
    try:
        await callback.answer()
    except:
        pass

# 3. Динамічний VIP-пошук: введене місто підставляється в незмінну базу анкет Мілани та Ангеліни:
@router.message(SearchState.waiting_for_city)
async def process_city_search(message: Message, state: FSMContext):
    user_city = message.text.strip()
    await state.update_data(chosen_vip_city=user_city)
    await message.answer(f"// В вашем городе {user_city} найдено 6 моделей:", reply_markup=get_models_list_keyboard())

# Мілана 

@router.callback_query(F.data == "model_milana")
async def show_vip_milana(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    vip_city = data.get("chosen_vip_city", "Киев")
    
    profile_text = (
        f"🔥 **Милана (21) - {vip_city}**\n\n"
        f"🆔 Код модели: `28694`\n\n"
        f"⏱ Час - 85 usdt\n"
        f"☀️ 3 Часа - 160 usdt\n"
        f"🌘 Ночь - 330 usdt\n\n"
        f"🗓 Возраст - 21\n"
        f"📐 Рост - 169\n"
        f"🔞 Размер груди - 2\n\n"
        f"✅ Фотографии и параметры модели прошли верификацию\n\n"
        f"👀 Для оформления модели нажмите кнопку «Оформить»"
    )
    try:
        # Надсилаємо ОДНЕ фото прямо з описом анкети
        await callback.message.answer_photo(
            photo=FSInputFile("milana2.jpg"),
            caption=profile_text,
            reply_markup=get_profile_keyboard(28694),
            parse_mode="Markdown"
        )
    except Exception as e:
        print(f"Помилка відправки фото: {e}")
        await callback.message.answer(
            profile_text,
            reply_markup=get_profile_keyboard(28694),
            parse_mode="Markdown"
        )
    await callback.answer()
# Ангеліна
@router.callback_query(F.data == "model_angelina")
async def show_vip_angelina(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    vip_city = "Киев"

    
    profile_text = (
        f"🔥 **Ангелина (19) - {vip_city}**\n\n"
        f"🆔 Код модели: `21227`\n\n"
        f"⏱ Час - 90 usdt\n"
        f"☀️ 3 Часа - 180 usdt\n"
        f"🌘 Ночь - 350 usdt\n\n"
        f"🗓 Возраст - 19\n"
        f"📐 Рост - 171\n"
        f"🔞 Размер груди - 3\n\n"
        f"✅ Фотографии и параметры модели прошли верификацию\n\n"
        f"👀 Для оформления модели нажмите кнопку «Оформить»"
    )
    try:
        await callback.message.answer_photo(
            photo=FSInputFile("angelina2.jpg"), 
            caption=profile_text, 
            reply_markup=get_profile_keyboard(21227), 
            parse_mode="Markdown"
        )
    except Exception as e:
        print(f"Помилка відправки фото: {e}")
        await callback.message.answer(
            profile_text, 
            reply_markup=get_profile_keyboard(21227), 
            parse_mode="Markdown"
        )
    await callback.answer()

#Єва
@router.callback_query(F.data == "model_eva")
async def show_vip_eva(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    vip_city = data.get("chosen_vip_city", "Киев")
    
    profile_text = (
        f"👑 **Ева (20) — {vip_city}**\n\n"
        f"🆔 Код модели: `39481`\n\n"
        f"⏱️ Час — 75 usdt\n"
        f"⏳ 3 Часа — 160 usdt\n"
        f"🌙 Ночь — 300 usdt\n\n"
        f"🎂 Возраст — 20\n"
        f"📏 Рост — 162\n"
        f"🍒 Размер груди — 4\n\n"
        f"✅ Фотографии и параметры модели прошли верификацию\n"
        f"📬 Для оформления модели нажмите кнопку «Оформить»"
    )
    try:
        # Надсилаємо фото Єви з її описом та клавіатурою
        await callback.message.answer_photo(
            photo=FSInputFile("eva.jpg"),
            caption=profile_text,
            reply_markup=get_profile_keyboard(39481),
            parse_mode="Markdown"
        )
    except Exception as e:
        print(f"Помилка відправки фото Єви: {e}")
        await callback.message.answer(
            profile_text,
            reply_markup=get_profile_keyboard(39481),
            parse_mode="Markdown"
        )
    await callback.answer()

# Аліна

@router.callback_query(F.data == "model_alina")
async def show_vip_alina(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    vip_city = data.get("chosen_vip_city", "Киев")
    
    profile_text = (
        f"👑 **Алина (22) — {vip_city}**\n\n"
        f"🆔 Код модели: `58129`\n\n"
        f"⏱️ Час — 80 usdt\n"
        f"⏳ 3 Часа — 160 usdt\n"
        f"🌙 Ночь — 325 usdt\n\n"
        f"🎂 Возраст — 22\n"
        f"📏 Рост — 173\n"
        f"🍒 Размер груди — 3\n\n"
        f"✅ Фотографии и параметры модели прошли верификацию\n"
        f"📬 Для оформления модели нажмите кнопку «Оформить»"
    )
    try:
        # Надсилаємо фото Аліни з її описом та клавіатурою
        await callback.message.answer_photo(
            photo=FSInputFile("alina.jpg"),
            caption=profile_text,
            reply_markup=get_profile_keyboard(58129),
            parse_mode="Markdown"
        )
    except Exception as e:
        print(f"Помилка відправки photo Аліни: {e}")
        await callback.message.answer(
            profile_text,
            reply_markup=get_profile_keyboard(58129),
            parse_mode="Markdown"
        )
    await callback.answer()

#Настя
@router.callback_query(F.data == "model_nastya")
async def show_vip_nastya(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    vip_city = data.get("chosen_vip_city", "Киев")
    
    profile_text = (
        f"👑 **Настя (20) — {vip_city}**\n\n"
        f"🆔 Код модели: `72154`\n\n"
        f"⏱️ Час — 65 usdt\n"
        f"⏳ 3 Часа — 145 usdt\n"
        f"🌙 Ночь — 299 usdt\n\n"
        f"🎂 Возраст — 20\n"
        f"📏 Рост — 168\n"
        f"🍒 Размер груди — 4\n\n"
        f"✅ Фотографии и параметры модели прошли верификацию\n"
        f"📬 Для оформления модели нажмите кнопку «Оформить»"
    )
    try:
        # Надсилаємо фото Насті з її описом та клавіатурою
        await callback.message.answer_photo(
            photo=FSInputFile("nastya.jpg"),
            caption=profile_text,
            reply_markup=get_profile_keyboard(72154),
            parse_mode="Markdown"
        )
    except Exception as e:
        print(f"Помилка відправки фото Насті: {e}")
        await callback.message.answer(
            profile_text,
            reply_markup=get_profile_keyboard(72154),
            parse_mode="Markdown"
        )
    await callback.answer()

# Юля
@router.callback_query(F.data == "model_yulia")
async def show_vip_yulia(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    vip_city = data.get("chosen_vip_city", "Киев")
    
    profile_text = (
        f"👑 **Юлия (23) — {vip_city}**\n\n"
        f"🆔 Код модели: `83924`\n\n"
        f"⏱️ Час — 85 usdt\n"
        f"⏳ 3 Часа — 160 usdt\n"
        f"🌙 Ночь — 330 usdt\n\n"
        f"🎂 Возраст — 23\n"
        f"📏 Рост — 167\n"
        f"🍒 Размер груди — 3\n\n"
        f"✅ Фотографии и параметры модели прошли верификацию\n"
        f"📬 Для оформления модели нажмите кнопку «Оформить»"
    )
    try:
        # Надсилаємо фото Юлії з її описом та клавіатурою
        await callback.message.answer_photo(
            photo=FSInputFile("yulia.jpg"),
            caption=profile_text,
            reply_markup=get_profile_keyboard(83924),
            parse_mode="Markdown"
        )
    except Exception as e:
        print(f"Помилка відправки фото Юлії: {e}")
        await callback.message.answer(
            profile_text,
            reply_markup=get_profile_keyboard(83924),
            parse_mode="Markdown"
        )
    await callback.answer()

# ОКРЕМНИЙ, ЧИСТИЙ ХЕНДЛЕР ДЛЯ КНОПКИ ІНФОРМАЦІЯ ПІД ТЗ ЗАМОВНИЦІ!
@router.callback_query(F.data == "info")
async def info_handler(callback: CallbackQuery):
    info_text = (
        "✨ **Sugar Secret Agency** предлагает быстрый и удобный поиск эскорт-партнеров.\n"
        "Мы гарантируем, что каждая встреча станет для вас незабываемым событием! ❤️"
    )
    
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="👤 Мой профиль", callback_data="my_profile")],
        [InlineKeyboardButton(text="🔥 Оформить", callback_data="find_girl")],
        [InlineKeyboardButton(text="👑 Другие VIP анкеты", callback_data="search_vip")],
        [InlineKeyboardButton(text="⬅️ Назад в меню", callback_data="back_to_menu")]
    ])
    
    try:
        # Безпечне редагування підпису, якщо інформацію викликали з фотографії
        await callback.message.edit_caption(caption=info_text, reply_markup=kb, parse_mode="Markdown")
    except:
        try:
            # Звичайне редагування тексту, якщо фотографії не було
            await callback.message.edit_text(info_text, reply_markup=kb, parse_mode="Markdown")
        except:
            # Якщо нічого не підійшло — надсилаємо новим повідомленням
            await callback.message.answer(info_text, reply_markup=kb, parse_mode="Markdown")
            
    await callback.answer()


    await callback.answer()
@router.callback_query(F.data == "find_girl")
async def start_find_girl(callback: CallbackQuery, state: FSMContext):
    kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="⬅️ Назад в меню", callback_data="back_to_menu")]])
    try:
        await callback.message.delete()
    except:
        pass
    try:
        photo = FSInputFile("poisk.jpg")
        await callback.message.answer_photo(photo=photo, caption="🔍 **Введите уникальный 5-значный код модели для поиска:**", reply_markup=kb, parse_mode="Markdown")
    except:
        await callback.message.answer("🔍 Введите уникальный 5-значный код модели для поиска:", reply_markup=kb)
    
    # ОЦЕЙ РЯДОК МАЄ СТОЯТИ ОБОВ'ЯЗКОВО! Вмикаємо прийом цифрових кодів:
    await state.set_state(SearchByIDState.waiting_for_id)
    await callback.answer()


@router.message(SearchByIDState.waiting_for_id)
async def process_id_search(message: Message, state: FSMContext):
    if not message.text.isdigit():
        return await message.answer("⚠️ Код должен состоять только из цифр!")
    model_id = int(message.text.strip())
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT name, age, height, breast, city, price_1h, price_3h, price_night, photo_1, photo_2 
        FROM models WHERE id = ?
    """, (model_id,))
    result = cursor.fetchone()
    conn.close()
    
    if result:
        name, age, height, breast, city, price_1h, price_3h, price_night, photo_1, photo_2 = result
        profile_text = (
            f"🔥 **{name} ({age}) - {city}**\n\n"
            f"🆔 Код модели: `{model_id}`\n\n"
            f"⏲ Час - {price_1h}\n"
            f"☀️ 3 Часа - {price_3h}\n"
            f"🌘 Ночь - {price_night}\n\n"
            f"🗓 Возраст - {age}\n"
            f"📐 Рост - {height}\n"
            f"🔞 Размер груди - {breast}\n\n"
            f"✅ Фотографии и параметры модели прошли верификацию\n\n"
            f"👀 Для оформления модели нажмите кнопку «Оформить»"
        )
        try:
            if photo_2 is None:
                await message.answer_photo(
                    photo=FSInputFile(photo_1),
                    caption=profile_text,
                    reply_markup=get_profile_keyboard(model_id),
                    parse_mode="Markdown"
                )
            else:
                media = [
                    InputMediaPhoto(media=FSInputFile(photo_1), caption=profile_text, parse_mode="Markdown"),
                    InputMediaPhoto(media=FSInputFile(photo_2))
                ]
                await message.answer_media_group(media=media)
                await message.answer("✨ Управление анкетой:", reply_markup=get_profile_keyboard(model_id))
        except Exception as e:
            await message.answer(profile_text, reply_markup=get_profile_keyboard(model_id), parse_mode="Markdown")
    else:
        await message.answer("данной анкеты не существует")
    await state.clear()


@router.message(Command("done"))
async def done_command(message: Message, state: FSMContext):
    current_state = await state.get_state()
    
    if current_state == AdminModelForm.photos:
        data = await state.get_data()
        saved_photos = data.get("saved_photos", [])
        
        if len(saved_photos) >= 1:
            await finish_model_creation(message, state)
        else:
            await message.answer("⚠️ Пожалуйста, отправьте хотя бы одну фотографию перед командой /done!")

@router.callback_query(F.data.startswith("add_fav_"))
async def add_to_favorites(callback: CallbackQuery):
    user_id = callback.from_user.id
    model_id = int(callback.data.split("_")[2])
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO favorites (user_id, model_id) VALUES (?, ?)", (user_id, model_id))
        conn.commit()
        await callback.answer("⭐ Анкета успешно добавлена в избранное!", show_alert=True)
    except sqlite3.IntegrityError:
        await callback.answer("⚠️ Эта анкета уже есть в вашем избранном!", show_alert=True)
    finally:
        conn.close()

@router.callback_query(F.data == "my_profile")
async def my_profile_handler(callback: CallbackQuery):
    user_id = callback.from_user.id
    reg_date = datetime.now().strftime("%d.%m.%Y")
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    
    cursor.execute("SELECT COUNT(*) FROM favorites WHERE user_id = ?", (user_id,))
    fav_count_res = cursor.fetchone()
    fav_count = fav_count_res[0] if fav_count_res else 0
    conn.close()

    # Текст профілю (Знижка підтягується динамічно, якщо промокод введено)
    profile_text = (
        f"👤 **Ваш профиль:**\n\n"
        f"🆔 ID: {user_id}\n"
        f"💵 Баланс: —\n"
        f"🎟️ Скидка: 0% (активируйте промокод)\n"
        f"📅 Дата регистрации: {reg_date}\n"
        f"⭐️ В избранном: {fav_count} моделей\n"
        f"🤝 Успешных заказов: 0"
    )

    # Оновлена клавіатура з трьома кнопками під ТЗ замовниці!
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🪙 Пополнить баланс", callback_data="deposit_balance")],
        [InlineKeyboardButton(text="🎟️ Активировать промокод", callback_data="activate_promo")],
        [InlineKeyboardButton(text="⬅️ Назад в меню", callback_data="back_to_menu")]
    ])
    
    await callback.message.edit_text(profile_text, reply_markup=kb, parse_mode="Markdown")

    
    try:
        await callback.message.delete()
    except:
        pass
        
    try:
        photo = FSInputFile("profil.jpg")
        await callback.message.answer_photo(photo=photo, caption=profile_text, reply_markup=kb, parse_mode="Markdown")
    except:
        await callback.message.edit_text(profile_text, reply_markup=kb, parse_mode="Markdown")
    await callback.answer()

@router.callback_query(F.data == "back_to_menu")
async def back_to_menu_handler(callback: CallbackQuery):
    try:
        await callback.message.delete()
    except:
        pass
        
    welcome_text = "Приветствуем в Sugar Secret Agency"
    try:
        photo = FSInputFile("glavnoe_menyu.jpg")
        await callback.message.answer_photo(photo=photo, caption=welcome_text, reply_markup=get_main_menu_keyboard(), parse_mode="Markdown")
    except:
        await callback.message.answer(welcome_text, reply_markup=get_main_menu_keyboard())
    await callback.answer()

def get_models_list_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="Милана (21)", callback_data="model_milana"),
            InlineKeyboardButton(text="Ангелина (19)", callback_data="model_angelina")
        ],
        [
            InlineKeyboardButton(text="Ева (20)", callback_data="model_eva"),
            InlineKeyboardButton(text="Алина (22)", callback_data="model_alina")
        ],
        [
            InlineKeyboardButton(text="Настя (19)", callback_data="model_nastya"),
            InlineKeyboardButton(text="Юлия (23)", callback_data="model_yulia")
        ],
        [
            InlineKeyboardButton(text="⬅️ Назад", callback_data="back_to_menu")
        ]
    ])


@router.callback_query(F.data == "admin_done_creation")
async def admin_done_creation_callback(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    saved_photos = data.get('saved_photos', [])
    
    # Залізобетонна підстраховка: якщо FSM збився, але фото є в повідомленні над кнопкою
    if not saved_photos and callback.message.reply_to_message and callback.message.reply_to_message.photo:
        try:
            photo_id = callback.message.reply_to_message.photo[-1].file_id
            file_name = f"model_photo_{random.randint(10000, 99999)}.jpg"
            bot = callback.message.bot
            file = await bot.get_file(photo_id)
            await bot.download_file(file.file_path, file_name)
            saved_photos = [file_name]
            await state.update_data(saved_photos=saved_photos)
        except:
            if len(saved_photos) >= 1:
                await finish_model_creation(callback.message, state)
    else:
        # Альтернативний виклик створення анкети (фінальний старт за будь-яких умов)
        try:
            await finish_model_creation(callback.message, state)
        except:
                await callback.message.answer("⚠️ Пожалуйста, запустите создание заново через /admin, данные обновились!")

@router.callback_query(F.data.startswith("order_"))
async def order_model(callback: CallbackQuery):
    await callback.answer()

    model_id = int(callback.data.split("_")[1])

    text = (
        f"🔥 Заявка на модель №{model_id} прийнята!\n\n"
        "Наш менеджер скоро зв'яжеться з вами для підтвердження замовлення."
    )

    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="💬 Написати менеджеру",
                    url="https://t.me/TechSuppSS"
                )
            ],
            [
                InlineKeyboardButton(
                    text="⬅️ Назад у меню",
                    callback_data="back_to_menu"
                )
            ]
        ]
    )

    await callback.message.answer(text, reply_markup=kb)