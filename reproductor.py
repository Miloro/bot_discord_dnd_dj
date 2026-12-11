"""Reproduce en bucle la lista de un tipo de música en un servidor."""

import asyncio
import logging
import random
import time
from pathlib import Path

import discord

import biblioteca

log = logging.getLogger("dj")

VOLUMEN_INICIAL = 0.5
PASO_VOLUMEN = 0.1


class Reproductor:
    def __init__(self, guild: discord.Guild):
        self.guild = guild
        self.loop = asyncio.get_running_loop()
        self.volumen = VOLUMEN_INICIAL
        self.tipo: str | None = None
        self.actual: Path | None = None
        self._cola: list[Path] = []
        self._fallos = 0
        self._inicio = 0.0
        # Identifica la reproducción vigente: el aviso de "terminó el tema" de una
        # reproducción ya reemplazada trae un número viejo y se ignora.
        self._turno = 0

    @property
    def voz(self) -> discord.VoiceClient | None:
        return self.guild.voice_client

    @property
    def pausado(self) -> bool:
        return self.voz is not None and self.voz.is_paused()

    def poner(self, tipo: str) -> None:
        self.detener()
        self.tipo = tipo
        self._siguiente()

    def saltar(self) -> None:
        if self.tipo:
            self._fallos = 0
            self._siguiente()

    def alternar_pausa(self) -> None:
        if self.voz is None:
            return
        if self.voz.is_paused():
            self.voz.resume()
        elif self.voz.is_playing():
            self.voz.pause()

    def cambiar_volumen(self, delta: float) -> None:
        self.volumen = round(min(1.0, max(0.0, self.volumen + delta)), 2)
        if self.voz and isinstance(self.voz.source, discord.PCMVolumeTransformer):
            self.voz.source.volume = self.volumen

    def detener(self) -> None:
        self._turno += 1
        self.tipo = self.actual = None
        self._cola = []
        self._fallos = 0
        if self.voz:
            self.voz.stop()

    def _siguiente(self) -> None:
        self._turno += 1
        turno = self._turno
        if self.voz is None or not self.voz.is_connected():
            self.detener()
            return

        # Se relee la carpeta en cada vuelta, así los temas nuevos entran solos.
        if not self._cola:
            self._cola = biblioteca.temas(self.tipo)
            random.shuffle(self._cola)
            # Evita repetir el mismo tema al empezar una vuelta nueva.
            if len(self._cola) > 1 and self._cola[0] == self.actual:
                self._cola.append(self._cola.pop(0))
        if not self._cola:
            self.detener()
            return

        self.actual = self._cola.pop(0)
        self.voz.stop()
        fuente = discord.PCMVolumeTransformer(
            discord.FFmpegPCMAudio(str(self.actual), options="-vn"), self.volumen
        )
        self._inicio = time.monotonic()
        self.voz.play(
            fuente,
            after=lambda error: self.loop.call_soon_threadsafe(self._termino, turno, error),
        )
        log.info("[%s] %s: %s", self.guild.name, self.tipo, self.actual.name)

    def _termino(self, turno: int, error: Exception | None) -> None:
        if turno != self._turno:
            return
        if error:
            log.error("Error reproduciendo %s: %s", self.actual, error)
        # Si todos los archivos fallan al instante, corta en vez de girar sin fin.
        if time.monotonic() - self._inicio < 1:
            self._fallos += 1
            if self._fallos >= max(3, len(biblioteca.temas(self.tipo))):
                log.error("No se pudo reproducir ningún tema de '%s'", self.tipo)
                self.detener()
                return
        else:
            self._fallos = 0
        self._siguiente()
