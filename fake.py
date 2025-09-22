import discord
import os
import random
import asyncio
from dotenv import load_dotenv
from discord.ext import commands
from discord.ui import Button, View


load_dotenv()
TOKEN = os.getenv("TOKEN")

intents = discord.Intents.default()
intents.guilds = True
intents.messages = True
intents.message_content = True
intents.voice_states = True

bot = commands.Bot(command_prefix='!', intents=intents)

MUSIC_FILES = [
    'farts-40.mp3',
    'farts-4.mp3',
    'long-fart.mp3',
    '1RdR16q.ogg',
    '8051b44f95a82b7.mp3',
    'diarrhea1.mp3',
    'farts-16.mp3',
    'farts-27.mp3',
    'farts-32.mp3',
    'farts-42.mp3',
    'farts-45.mp3'
]


class MyButtonsView(View):
    def __init__(self, bot_instance):
        super().__init__(timeout=60)
        self.bot_instance = bot_instance

    @discord.ui.button(label="💩", style=discord.ButtonStyle.primary, custom_id="shi_butt")
    async def shi_button_callback(self, interaction: discord.Interaction, button: Button):
        await interaction.response.send_message(f"💩")

        guild = interaction.guild
        if guild:
            await self.bot_instance.helper(guild)
        else:
            print("Не удалось получить guild из взаимодействия.")

    async def on_timeout(self):
        if hasattr(self, 'message') and self.message:
            try:
                await self.message.edit(content="Кал истёк", view=None)
            except discord.NotFound:
                print("Сообщение для редактирования не найдено (возможно, было удалено).")
            except discord.HTTPException as e:
                print(f"Ошибка при редактировании сообщения: {e}")


@bot.event
async def on_ready():
    print(f'Бот запущен как {bot.user}')
    bot.voice_client = None
    bot.voice_channel_id = None


@bot.command(name='кал')
async def send_buttons(ctx):
    view = MyButtonsView(bot)
    view.message = await ctx.send("ЖМИ", view=view)


async def play_music_func(self, channel):
    if self.voice_client is not None and self.voice_client.is_connected():
        await self.voice_client.move_to(channel)
    else:
        try:
            self.voice_client = await channel.connect()
        except discord.ClientException as e:
            print(f"Не могу подключиться к голосовому каналу: {e}")
            return
        except asyncio.TimeoutError:
            print("Таймаут при подключении к голосовому каналу.")
            return

    self.voice_channel_id = channel.id

    if self.voice_client.is_playing():
        self.voice_client.stop()

    selected_file_name = random.choice(MUSIC_FILES)
    full_music_path = os.path.join(os.getcwd(), selected_file_name)

    if not os.path.exists(full_music_path):
        print(f"Ошибка: Файл музыки не найден по пути: {full_music_path}")
        return

    try:
        source = discord.FFmpegPCMAudio(source=full_music_path)
        self.voice_client.play(source, after=lambda e: print(f'Музыка закончилась: {e}') if e else None)
        self.voice_client.source = discord.PCMVolumeTransformer(self.voice_client.source)
        self.voice_client.source.volume = 1
        print(f"Начал воспроизведение {selected_file_name} в {channel.name}")
    except Exception as e:
        print(f"Ошибка при воспроизведении музыки: {e}")


bot.play_music = play_music_func.__get__(bot, commands.Bot)


async def helper_func(self, guild):
    voice_channel = discord.utils.find(
        lambda c: isinstance(c, discord.VoiceChannel) and len(c.members) > 0 and c.guild == guild,
        guild.channels
    )
    if voice_channel:
        print(f"Нашёл ГС с людьми: {voice_channel.name} на сервере {guild.name}")
        await self.play_music(voice_channel)
    else:
        print(f"Не нашёл ГС с людьми на сервере {guild.name}")


bot.helper = helper_func.__get__(bot, commands.Bot)

bot.run(TOKEN)