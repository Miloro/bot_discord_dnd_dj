"""Panel de botones: un botón por tipo de música y una fila de controles."""

import unicodedata

import discord

import biblioteca
from reproductor import PASO_VOLUMEN, Reproductor

# Discord permite 5 filas; la última es para los controles.
POR_FILA = 4
MAX_TIPOS = POR_FILA * 4

EMOJIS = {
    "combate": "⚔️",
    "jefe_final": "🐉",
    "bosque": "🌲",
    "taberna": "🍺",
    "viaje": "🐎",
    "descanso": "🏕️",
    "mazmorra": "🕸️",
    "tension": "👁️",
    "terror": "💀",
    "ciudad": "🏰",
    "emotivo": "🎻",
    "victoria": "🏆",
}


def nombre_visible(tipo: str) -> str:
    return tipo.replace("_", " ").capitalize()


# Discord no deja fijar el ancho de un botón: depende del texto. Para emparejarlos
# se rellena cada nombre con espacios, estimando su ancho en milésimas de em.
ANCHOS = {
    **dict.fromkeys("iIjl.,:;'|!", 250),
    **dict.fromkeys("frt()- ", 320),
    **dict.fromkeys("ckszvxyJ", 510),
    **dict.fromkeys("ABEKPSVXYZ&", 680),
    **dict.fromkeys("CDGHNOQRUw", 735),
    **dict.fromkeys("mMW", 880),
}
ESPACIOS = [("\u2002", 500), ("\u2006", 167)]
# Discord recorta los espacios de los bordes; este carácter vacío los protege.
BORDE = "\u2800"


def ancho(nombre: str) -> int:
    base = unicodedata.normalize("NFD", nombre)
    return sum(ANCHOS.get(c, 560) for c in base if not unicodedata.combining(c))


def espacios(medida: float) -> str:
    relleno = ""
    for espacio, tam in ESPACIOS:
        cantidad = int(medida / tam + (0.5 if tam == ESPACIOS[-1][1] else 0))
        relleno += espacio * cantidad
        medida -= cantidad * tam
    return relleno


def etiqueta(tipo: str, objetivo: int) -> str:
    nombre = nombre_visible(tipo)
    if len(nombre) > 20:
        nombre = nombre[:19] + "…"
    falta = max(0, objetivo - ancho(nombre))
    izquierda = espacios(falta / 2)
    usado = sum(izquierda.count(e) * tam for e, tam in ESPACIOS)
    return BORDE + izquierda + nombre + espacios(max(0, falta - usado)) + BORDE


def texto(rep: Reproductor) -> str:
    lineas = ["## 🎲 DJ de la mesa"]
    if rep.tipo and rep.actual:
        icono = "⏸️" if rep.pausado else "▶️"
        tema = discord.utils.escape_markdown(rep.actual.stem)
        lineas.append(f"{icono} **{nombre_visible(rep.tipo)}** · {tema}")
    else:
        lineas.append("Elegí un tipo de música.")
    lineas.append(f"🔊 {rep.volumen:.0%}")
    todos = biblioteca.tipos()
    if not todos:
        lineas.append("⚠️ No hay carpetas dentro de `musicas/`.")
    elif len(todos) > MAX_TIPOS:
        lineas.append(f"⚠️ Se muestran {MAX_TIPOS} de {len(todos)} carpetas.")
    return "\n".join(lineas)


class Boton(discord.ui.Button):
    def __init__(self, accion, **kwargs):
        super().__init__(**kwargs)
        self.accion = accion

    async def callback(self, interaction: discord.Interaction):
        if self.view.rep.voz is None:
            await interaction.response.edit_message(
                content="No estoy en un canal de voz. Usá `/join`.", view=None
            )
            return
        self.accion()
        # Panel nuevo en cada clic: así aparecen las carpetas recién agregadas.
        await interaction.response.edit_message(
            content=texto(self.view.rep), view=Panel(self.view.rep)
        )


class Panel(discord.ui.View):
    def __init__(self, rep: Reproductor):
        super().__init__(timeout=None)
        self.rep = rep
        verde, gris = discord.ButtonStyle.success, discord.ButtonStyle.secondary

        tipos = biblioteca.tipos()[:MAX_TIPOS]
        objetivo = max((ancho(nombre_visible(t)[:20]) for t in tipos), default=0)
        for i, tipo in enumerate(tipos):
            self.add_item(
                Boton(
                    lambda t=tipo: rep.poner(t),
                    label=etiqueta(tipo, objetivo),
                    emoji=EMOJIS.get(tipo.lower(), "🎵"),
                    style=verde if tipo == rep.tipo else discord.ButtonStyle.primary,
                    disabled=not biblioteca.temas(tipo),
                    row=i // POR_FILA,
                )
            )

        controles = [
            ("▶️" if rep.pausado else "⏸️", rep.alternar_pausa),
            ("⏭️", rep.saltar),
            ("🔉", lambda: rep.cambiar_volumen(-PASO_VOLUMEN)),
            ("🔊", lambda: rep.cambiar_volumen(PASO_VOLUMEN)),
            ("🔄", lambda: None),
        ]
        for emoji, accion in controles:
            self.add_item(Boton(accion, emoji=emoji, style=gris, row=4))

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.permissions.administrator:
            return True
        await interaction.response.send_message(
            "Solo los administradores pueden usar el DJ.", ephemeral=True
        )
        return False
