import discord
from discord.ext import commands
import os
import asyncio

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    print(f"✅ Bot conectado como {bot.user}")

async def load_cogs():
    # Carrega todos os arquivos .py da pasta cogs
    for filename in os.listdir("./cogs"):
        if filename.endswith(".py"):
            try:
                await bot.load_extension(f"cogs.{filename[:-3]}")
                print(f"🔌 Cog carregado: {filename}")
            except Exception as e:
                print(f"⚠️ Erro ao carregar {filename}: {e}")

async def main():
    async with bot:
        await load_cogs()
        await bot.start("Seu_token_aqui")  # ⚠️ Coloque seu token aqui
        
# Executa o bot
asyncio.run(main())