#!/usr/bin/env python3
"""Пробуем звонок - Telegram позвонит и робот продиктует код"""
import sys, os, asyncio
from telethon import TelegramClient
from telethon.tl.functions.auth import SendCodeRequest
from telethon.tl.types import CodeSettings
from telethon.tl.types.auth import SentCodeTypeCall

PHONES = {"main": "+79214089990", "second": "+79956238286"}
API_IDS = {"main": 29627607, "second": 27665061}
API_HASHES = {"main": "31f56454685ca3c8b5ada285f8db7473", "second": "d342d81185ca4402c848418aa13ea12b"}

async def go():
    name = sys.argv[1]
    phone = PHONES[name]
    api_id = API_IDS[name]
    api_hash = API_HASHES[name]
    workdir = "/opt/data/telegram-sessions"
    os.makedirs(workdir, exist_ok=True)
    client = TelegramClient(f"{workdir}/{name}", api_id, api_hash)
    await client.connect()
    if await client.is_user_authorized():
        me = await client.get_me()
        print(f"УЖЕ АВТОРИЗОВАН: {me.first_name}")
        return
    
    # Пробуем разные настройки для принудительного звонка
    for i, settings in enumerate([
        CodeSettings(),                         # обычный
        CodeSettings(allow_flashcall=True),      # флеш-звонок (сбрасывает и перезванивает)
    ]):
        print(f"\nПопытка {i+1}...")
        try:
            r = await client(SendCodeRequest(phone, api_id, api_hash, settings))
            if isinstance(r.type, SentCodeTypeCall):
                print("ЗВОНОК! Ответь на вызов, робот продиктует код.")
                break
            else:
                t = type(r.type).__name__
                print(f"Не звонок: {t}")
                if i == 0:
                    print("Пробую ещё раз с флеш-звонком...")
                continue
        except Exception as e:
            print(f"Ошибка: {e}")
    
    phc = r.phone_code_hash if 'r' in dir() else None
    print(f"\nphone_code_hash: {phc}")
    print("\n" + "="*50)
    print("Сейчас будет звонок на номер +7 921 408-99-90")
    print("ОТВЕТЬ НА ЗВОНОК — робот продиктует код")
    print("Напиши код цифрами сюда:")
    print("="*50)
    code = sys.stdin.readline().strip()
    if code:
        try:
            await client.sign_in(phone=phone, code=code, phone_code_hash=phc)
            me = await client.get_me()
            print(f"\nУСПЕХ! {me.first_name} | {me.id}")
        except Exception as e:
            print(f"Ошибка: {e}")
    await client.disconnect()

asyncio.run(go())
