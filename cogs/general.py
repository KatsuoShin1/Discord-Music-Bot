import discord
from discord.ext import commands

class General(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="join")
    async def join(self, ctx):
        if ctx.author.voice:
            await ctx.author.voice.channel.connect()
            await ctx.send("Conectado ao canal de voz.")
        else:
            await ctx.send("Você não está em um canal de voz.")

    @commands.command(name="leave")
    async def leave(self, ctx):
        if ctx.voice_client:
            await ctx.voice_client.disconnect()
            await ctx.send("Desconectado.")
        else:
            await ctx.send("Não estou conectado.")

    @commands.command(name="bothelp")
    async def bothelp(self, ctx):
        await ctx.send(
            "**🎵 Comandos:**\n"
            "`!play <nome/link>`\n"
            "`!skip`\n"
            "`!clear`\n"
            "`!join`\n"
            "`!leave`\n"
        )

async def setup(bot):
    await bot.add_cog(General(bot))