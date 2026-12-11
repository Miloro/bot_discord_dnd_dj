# 🎲 Bot DJ para D&D

Bot de Discord que pone música ambiental en bucle durante las partidas. Cada
subcarpeta de `musicas/` es un botón del panel. Solo lo usan los administradores
del servidor.

## Requisitos

- [Git](https://git-scm.com/downloads)
- [Docker](https://docs.docker.com/get-started/get-docker/) con Docker Compose
- Un servidor de Discord donde tengas permiso de **Administrador**
- Un token de bot de Discord (se explica en el paso 1)

Python y ffmpeg no hacen falta: vienen dentro del contenedor.

## Instalación

### 1. Crear el bot en Discord

Si ya tenés el token y el bot está en tu servidor, pasá al paso 3.

1. Entrá al [Developer Portal](https://discord.com/developers/applications?new_application=true),
   poné un nombre y tocá **Create**.
2. En **General Information**, copiá el **Application ID**.
3. En **Bot**, tocá **Reset Token** y copiá el token. Se muestra una sola vez.

No hace falta la *Public Key* ni activar ningún *Privileged Gateway Intent*.

### 2. Invitarlo a tu servidor

Reemplazá `APPLICATION_ID` en este enlace, abrilo y elegí tu servidor:

```
https://discord.com/oauth2/authorize?client_id=APPLICATION_ID&scope=bot+applications.commands&permissions=3146752&integration_type=0
```

Los permisos que pide son ver canales, conectarse y hablar.

### 3. Descargar el proyecto

```sh
git clone https://github.com/Miloro/bot_discord_dnd_dj.git
cd bot_discord_dnd_dj
cp .env.example .env
```

### 4. Configurar el token

Abrí el archivo `.env` y pegá el token, sin espacios ni comillas:

```
DISCORD_TOKEN=tu_token
```

> ⚠️ No compartas el token ni lo subas a GitHub. Si se filtra, generá otro con
> **Reset Token**.

### 5. Agregar música

Copiá tus archivos en las subcarpetas de `musicas/`. La música no se sube a
GitHub, así que hay que copiarla en cada máquina.

### 6. Levantarlo

```sh
docker compose up -d --build
```

Para comprobar que anda, `docker compose logs` tiene que mostrar
`Conectado como ...`.

El bot vuelve a arrancar solo cuando se inicia Docker, salvo que lo hayas apagado
a mano. En Linux, para que Docker inicie con la PC: `sudo systemctl enable docker`.

## Uso

Entrá a un canal de voz y escribí `/join`.

| Comando  | Qué hace                                        |
| -------- | ----------------------------------------------- |
| `/join`  | Entra a tu canal de voz y abre el panel         |
| `/leave` | Corta la música y sale del canal                |

| Botón     | Qué hace                                       |
| --------- | ---------------------------------------------- |
| ⏸️ / ▶️   | Pausa o reanuda                                |
| ⏭️        | Pasa al siguiente tema                         |
| 🔉 / 🔊   | Baja o sube el volumen                         |
| 🔄        | Actualiza el panel                             |

El panel solo lo ve quien usó `/join`. Si recargás Discord o se reinicia el bot,
usá `/join` de nuevo.

## Música

```
musicas/
├── combate/
│   ├── tema_1.mp3
│   └── tema_2.ogg
└── jefe_final/        → botón "Jefe final"
    └── dragon.mp3
```

- **Tipo nuevo:** creá una carpeta y tocá 🔄. No hace falta reiniciar.
- **Formatos:** mp3, ogg, opus, wav, flac, m4a, aac y webm.
- **Orden:** al azar, y se vuelve a mezclar en cada vuelta.
- **Carpetas vacías:** el botón aparece en gris.
- **Máximo:** 16 tipos, en orden alfabético.
- **Emojis:** las carpetas nuevas usan 🎵. Se cambian en `EMOJIS`, en `panel.py`.

## Mantenimiento

```sh
docker compose logs -f                      # ver qué está haciendo
docker compose restart                      # reiniciarlo
docker compose down                         # apagarlo
git pull && docker compose up -d --build    # actualizarlo
```

Después de cambiar el `.env` o el código: `docker compose up -d --build`.

## Problemas comunes

**No aparecen los comandos.** Recargá Discord con Ctrl+R. Si siguen sin aparecer,
fijate que seas administrador y que hayas invitado al bot con el enlace del paso 2.

**El bot se reinicia todo el tiempo.** Mirá `docker compose logs`. Casi siempre el
token del `.env` falta o es incorrecto.

**El bot reproduce pero no se escucha.**
1. Fijate que Discord no esté en mute en el mezclador de sonido de tu sistema.
2. Hacé clic derecho sobre el bot en el canal y revisá su volumen.
3. No actualices `davey` a 0.2 en `requirements.txt`: con `discord.py` 2.7.1 deja
   al bot sin sonido.

**Los botones dan error.** El panel quedó viejo: usá `/join` de nuevo.

**Responde dos veces o se comporta raro.** Puede estar corriendo en dos lugares
con el mismo token. Dejá uno solo.

## Archivos

| Archivo                       | Contenido                             |
| ----------------------------- | ------------------------------------- |
| `bot.py`                      | Arranque y comandos                   |
| `panel.py`                    | Botones del panel                     |
| `reproductor.py`              | Reproducción en bucle                 |
| `biblioteca.py`               | Lectura de las carpetas de `musicas/` |
| `compose.yaml` y `Dockerfile` | Contenedor                            |
