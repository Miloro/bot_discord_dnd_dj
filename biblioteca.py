"""Lee los tipos de música desde las subcarpetas de musicas/."""

from pathlib import Path

RAIZ = Path(__file__).parent / "musicas"
EXTENSIONES = {".mp3", ".ogg", ".opus", ".wav", ".flac", ".m4a", ".aac", ".webm"}


def tipos() -> list[str]:
    """Nombres de las subcarpetas, en orden alfabético."""
    if not RAIZ.is_dir():
        return []
    return sorted(
        (c.name for c in RAIZ.iterdir() if c.is_dir() and not c.name.startswith(".")),
        key=str.casefold,
    )


def temas(tipo: str) -> list[Path]:
    """Archivos de audio de un tipo (incluye los que estén en subcarpetas)."""
    return sorted(
        a
        for a in (RAIZ / tipo).rglob("*")
        if a.is_file() and a.suffix.lower() in EXTENSIONES and not a.name.startswith(".")
    )
