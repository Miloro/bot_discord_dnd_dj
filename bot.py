"""Bot DJ para partidas de D&D."""

import logging
import os
import shutil
import sys

import discord
from discord import app_commands
from dotenv import load_dotenv

from panel import Panel, texto
from reproductor import Reproductor

log = logging.getLogger("dj")


class BotDJ(discord.Client):
    def __init__(self):
        super().__init__(intents=discord.Intents.default())
        self.tree = app_commands.CommandTree(self)
        self.reproductores: dict[int, Reproductor] = {}

    async def setup_hook(self):
        await self.tree.sync()

    async def on_ready(self):
        log.info("Conectado como %s en %d servidor(es)", self.user, len(self.guilds))

    def reproductor(self, guild: discord.Guild) -> Reproductor:
        if guild.id not in self.reproductores:
            self.reproductores[guild.id] = Reproductor(guild)
        return self.reproductores[guild.id]


bot = BotDJ()


@bot.tree.command(name="join", description="Une el DJ a tu canal de voz y abre el panel")
@app_commands.guild_only()
@app_commands.default_permissions(administrator=True)
@app_commands.checks.has_permissions(administrator=True)
async def join(interaction: discord.Interaction):
    await interaction.response.defer(ephemeral=True)
    estado = interaction.user.voice
    if estado is None or estado.channel is None:
        await interaction.followup.send("Primero entrá a un canal de voz.", ephemeral=True)
        return

    canal = estado.channel
    permisos = canal.permissions_for(interaction.guild.me)
    if not (permisos.view_channel and permisos.connect and permisos.speak):
        await interaction.followup.send(
            f"Me faltan permisos para conectarme o hablar en {canal.mention}.", ephemeral=True
        )
        return

    voz = interaction.guild.voice_client
    if voz is None:
        await canal.connect(self_deaf=True)
    elif voz.channel != canal:
        await voz.move_to(canal)

    rep = bot.reproductor(interaction.guild)
    await interaction.followup.send(texto(rep), view=Panel(rep), ephemeral=True)


@bot.tree.command(name="leave", description="Detiene la música y saca al DJ del canal de voz")
@app_commands.guild_only()
@app_commands.default_permissions(administrator=True)
@app_commands.checks.has_permissions(administrator=True)
async def leave(interaction: discord.Interaction):
    voz = interaction.guild.voice_client
    if voz is None:
        await interaction.response.send_message("No estoy en ningún canal.", ephemeral=True)
        return
    await interaction.response.defer(ephemeral=True)
    bot.reproductor(interaction.guild).detener()
    await voz.disconnect(force=True)
    await interaction.followup.send("👋 Hasta la próxima aventura.", ephemeral=True)


@bot.tree.error
async def al_fallar(interaction: discord.Interaction, error: app_commands.AppCommandError):
    if isinstance(error, app_commands.MissingPermissions):
        mensaje = "Solo los administradores pueden usar el DJ."
    else:
        log.error("Error en un comando", exc_info=error)
        mensaje = "Algo salió mal. Revisá la consola del bot."
    if interaction.response.is_done():
        await interaction.followup.send(mensaje, ephemeral=True)
    else:
        await interaction.response.send_message(mensaje, ephemeral=True)


def main():
    load_dotenv()
    token = os.getenv("DISCORD_TOKEN", "").strip()
    if not token:
        sys.exit("Falta DISCORD_TOKEN en el archivo .env")
    if shutil.which("ffmpeg") is None:
        sys.exit("Falta instalar ffmpeg")
    bot.run(token, root_logger=True)


if __name__ == "__main__":
    main()
