#!/usr/bin/env python3
"""Telethon авторизация — данные хардкожены, запуск: tg-auth-simple.py <main|second>"""
import sys, os, asyncio
from telethon import TelegramClient
from telethon.errors import *
from telethon.tl.functions.auth import SendCodeRequest, ResendCodeRequest, CheckPasswordRequest
from telethon.tl.types import CodeSettings
from telethon.tl.types.auth import SentCodeTypeSms, SentCodeTypeCall, SentCodeTypeApp

# ВНИМАНИЕ: номера строго без маскировки, иначе PHONE_NUMBER_INVALID
PHONES = {"main": "+79214089990", "second": "+79956238286"}
API_IDS = {"main": 29627607, "second": 27665061}
API_HASHES = {"main": "31f56454685ca3c8b5ada285f8db7473", "second": "d342d81185ca4402c848418aa13ea12b"}

async def go():
    name = sys.argv[1] if len(sys.argv) > 1 else "main"
    phone = PHONES[name]
    api_id = API_IDS[name]
    api_hash = API_HASHES[name]
    workdir = "/opt/data/telegram-sessions"
    os.makedirs(workdir, exist_ok=True)
    print(f"АККАУНТ: {name} | НОМЕР: {phone}")

    client = TelegramClient(f"{workdir}/{name}", api_id, api_hash)
    await client.connect()

    if await client.is_user_authorized():
        me = await client.get_me()
        print(f"УЖЕ АВТОРИЗОВАН: {me.first_name} @{me.username or '—'}")
        return

    print("Отправляю код...")
    result = await client(SendCodeRequest(phone, api_id, api_hash, CodeSettings()))
    stype = type(result.type).__name__
    method = "SMS" if isinstance(result.type, SentCodeTypeSms) else \
             "ЗВОНОК" if isinstance(result.type, SentCodeTypeCall) else "Telegram APP"
    print(f"Тип: {method}")

    if isinstance(result.type, SentCodeTypeApp):
        try:
            result = await client(ResendCodeRequest(phone, result.phone_code_hash))
            method = "SMS" if isinstance(result.type, SentCodeTypeSms) else \
                     "ЗВОНОК" if isinstance(result.type, SentCodeTypeCall) else "APP"
            print(f"Переключили: {method}")
        except:
            pass

    print()
    print("="*50)
    print("Код придёт: ", end="")
    if isinstance(result.type, SentCodeTypeSms): print("в SMS")
    elif isinstance(result.type, SentCodeTypeCall): print("звонок от робота")
    else: print("в Telegram на телефоне (синяя иконка)")
    print("="*50)

    code = sys.stdin.readline().strip()
    if not code:
        print("Нет кода")
        await client.disconnect()
        sys.exit(1)
    try:
        await client.sign_in(phone=phone, code=code, phone_code_hash=result.phone_code_hash)
    except SessionPasswordNeededError:
        print("2FA пароль:")
        pwd = sys.stdin.readline().strip()
        if pwd: await client(CheckPasswordRequest(pwd))
        else: sys.exit(1)
    except Exception as e:
        print(f"Ошибка: {e}")
        await client.disconnect()
        sys.exit(1)

    me = await client.get_me()
    print(f"\n✅ {me.first_name} | ID: {me.id} | @{me.username or '—'}")
    await client.disconnect()

asyncio.run(go())
