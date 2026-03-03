import discord
from discord.ext import commands
import asyncio
import yt_dlp as youtube_dl
import os

ytdl_format_options = {
    "format": "140",
    "noplaylist": True,
    "quiet": True,
    "no_warnings": True,
    "default_search": "ytsearch",
    "outtmpl": "%(title)s.%(ext)s",
    "http_headers": {"User-Agent": "Mozilla/5.0"},
    "postprocessors": [{
        "key": "FFmpegExtractAudio",
        "preferredcodec": "m4a",
        "preferredquality": "192",
    }],
    "js_runtime": "node"
}
ffmpeg_options = {"options": "-vn"}
ytdl = youtube_dl.YoutubeDL(ytdl_format_options)

queues = {}
history = {}

def get_queue(guild_id):
    if guild_id not in queues:
        queues[guild_id] = []
    return queues[guild_id]

def get_history(guild_id):
    if guild_id not in history:
        history[guild_id] = []
    return history[guild_id]

class MusicControls(discord.ui.View):
    def __init__(self, ctx):
        super().__init__()
        self.ctx = ctx

    @discord.ui.button(label="⏸️ Pause", style=discord.ButtonStyle.secondary)
    async def pause_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if self.ctx.voice_client and self.ctx.voice_client.is_playing():
            self.ctx.voice_client.pause()
            await interaction.response.send_message("⏸️ Música pausada!", ephemeral=True)
        else:
            await interaction.response.send_message("Nenhuma música está tocando.", ephemeral=True)

    @discord.ui.button(label="▶️ Resume", style=discord.ButtonStyle.success)
    async def resume_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if self.ctx.voice_client and self.ctx.voice_client.is_paused():
            self.ctx.voice_client.resume()
            await interaction.response.send_message("▶️ Música retomada!", ephemeral=True)
        else:
            await interaction.response.send_message("Nenhuma música está pausada.", ephemeral=True)

    @discord.ui.button(label="⏭️ Skip", style=discord.ButtonStyle.primary)
    async def skip_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if self.ctx.voice_client and self.ctx.voice_client.is_playing():
            self.ctx.voice_client.stop()
            await interaction.response.send_message("⏭️ Música pulada!", ephemeral=True)
        else:
            await interaction.response.send_message("Não há música tocando no momento.", ephemeral=True)

    @discord.ui.button(label="🗑️ Clear", style=discord.ButtonStyle.danger)
    async def clear_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        queues[self.ctx.guild.id] = []
        await interaction.response.send_message("🗑️ Fila limpa!", ephemeral=True)

class Music(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    async def play_next(self, ctx):
        queue = get_queue(ctx.guild.id)
        hist = get_history(ctx.guild.id)

        if not queue:
            await ctx.send("A fila terminou! 🎶")
            if ctx.voice_client:
                await ctx.voice_client.disconnect()
            return

        song = queue.pop(0)
        loop = asyncio.get_event_loop()
        info = await loop.run_in_executor(
            None,
            lambda: ytdl.extract_info(song["youtube_url"], download=False)
        )

        stream_url = info["url"]  # link direto para o áudio
        print("🔗 Stream URL:", stream_url)

        source = discord.PCMVolumeTransformer(
            discord.FFmpegPCMAudio(stream_url, **ffmpeg_options),
            volume=1.0
        )


        def after_playing(error):
            if not ctx.voice_client.is_playing():
                asyncio.run_coroutine_threadsafe(self.play_next(ctx), self.bot.loop)

        ctx.voice_client.play(source, after=after_playing)
        hist.append(song["youtube_url"])

        embed = discord.Embed(title="🎵 Tocando agora", description=f"**{info.get('title')}**", color=discord.Color.blue())
        embed.add_field(name="Duração", value=f"{int(info.get('duration', 0)//60)} min")
        if info.get("thumbnail"):
            embed.set_thumbnail(url=info.get("thumbnail"))

        view = MusicControls(ctx)
        await ctx.send(embed=embed, view=view)

    @commands.command(name="play")
    async def play(self, ctx, *, query: str = None):
        if not query:
            await ctx.send("❌ Use: `!play nome ou link`")
            return
        if ctx.voice_client is None:
            if ctx.author.voice:
                await ctx.author.voice.channel.connect()
            else:
                await ctx.send("Você precisa entrar em um canal de voz.")
                return
        if not query.startswith("http"):
            query = f"ytsearch:{query}"
        queue = get_queue(ctx.guild.id)
        info = await asyncio.get_event_loop().run_in_executor(None, lambda: ytdl.extract_info(query, download=False))
        queue.append({"title": info["title"], "youtube_url": info["webpage_url"]})
        await ctx.send(f"🎶 Adicionado: **{info['title']}**")
        if not ctx.voice_client.is_playing():
            await self.play_next(ctx)

    @commands.command(name="skip")
    async def skip(self, ctx):
        if ctx.voice_client and ctx.voice_client.is_playing():
            ctx.voice_client.stop()
            await ctx.send("⏭️ Música pulada!")
        else:
            await ctx.send("Não há música tocando no momento.")

    @commands.command(name="clear")
    async def clear(self, ctx):
        queues[ctx.guild.id] = []
        await ctx.send("🗑️ Fila limpa!")

async def setup(bot):
    await bot.add_cog(Music(bot))