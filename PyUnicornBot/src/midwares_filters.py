import asyncio
import logging
from aiogram import BaseMiddleware
from aiogram.client.session.middlewares.base import BaseRequestMiddleware
from aiogram.exceptions import TelegramRetryAfter
from aiogram.types import Message
from aiogram.filters import BaseFilter
from src.tools.user import update_user

MAX_ATTEMPTS = 5

class UserUpdateMiddleware(BaseMiddleware):
    async def __call__(self, handler, event, data):
        user = None

        if event.message:
            user = event.message.from_user
        elif event.callback_query:
            user = event.callback_query.from_user

        if user:
            update_user(user)

        return await handler(event, data)


class RetryAfterMiddleware(BaseRequestMiddleware):
    async def __call__(self, make_request, bot, method):
        for attempt in range(1, MAX_ATTEMPTS+1):
            try:
                return await make_request(bot, method)
            except TelegramRetryAfter as e:
                if attempt == MAX_ATTEMPTS:
                    raise
                logging.warning(f'429: чекаю {e.retry_after} с (спроба {attempt})')
                await asyncio.sleep(e.retry_after)


class GroupOnlyFilter(BaseFilter):
    async def __call__(self, message: Message) -> bool:
        if message.chat.type == 'private':
            await message.answer('Цю команду можна використати тільки в групі 🧌')
            return False
        return True


class ReplyOnlyFilter(BaseFilter):
    async def __call__(self, message: Message) -> bool:
        if not message.reply_to_message:
            await message.answer('Шановний представник виду <i>Homo Sapiens</i>, команду необхідно писати у '
                        'ВІДПОВІДЬ на повідомлення 🧌', parse_mode='HTML')
            return False
        return True
