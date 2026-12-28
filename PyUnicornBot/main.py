import asyncio
import logging

from aiogram import Bot, Dispatcher

from src.config import TOKEN
from src.tools import numbers as num
from src.tools import blackjack as bj
from src import midwares_filters as mwf
from src.handlers import routers

bot = Bot(token=TOKEN)
dp = Dispatcher()

dp.update.middleware(mwf.UserUpdateMiddleware())
bot.session.middleware(mwf.RetryAfterMiddleware())

for router in routers:
    dp.include_router(router)


async def notify_stale(stale_chat_ids: list[str], game_name: str) -> None:
    for str_chat_id in stale_chat_ids:
        try:
            await bot.send_message(int(str_chat_id), f'🗑 Гру "{game_name}" видалено через бездіяльність (більше доби без активності).')
        except Exception:
            pass  # бота могли видалити з чату/заблокувати за цей час


async def cleanup_stale_games_loop() -> None:
    while True:
        await asyncio.sleep(60 * 60)  # раз на годину
        await notify_stale(num.cleanup_stale_games(), 'Числа')
        await notify_stale(bj.cleanup_stale_games(), 'Блекджек')


async def main() -> None:
    asyncio.create_task(cleanup_stale_games_loop())
    await dp.start_polling(bot, allowed_updates=['message', 'callback_query', 'inline_query', 'message_reaction'])


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format='%(levelname)s %(name)s: %(message)s')
    asyncio.run(main())
