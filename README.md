# 🎙️ VIMU JARVIS — Asistente de Buenos Días

> *"Buenos días, Villegas. ¿Qué vamos a realizar el día de hoy?"*

Asistente estilo JARVIS que detecta **2 aplausos** → reproduce música + saludo TTS con voz neutral española.

---

## ⚡ Características

- 🎤 **Detección de aplausos** en tiempo real (micrófono)
- 🗣️ **TTS neuronal** con Microsoft Edge (voz `es-ES-AlvaroNeural` — español neutro de España)
- 🎵 **Reproducción de música** mientras habla
- ⚙️ **Configurable** — threshold, número de aplausos, texto, voz, archivo de música

---

## 🛠️ Requisitos

### Ubuntu / Debian / Raspberry Pi OS

```bash
# Instalar dependencias del sistema
sudo apt-get update
sudo apt-get install -y portaudio19-dev sox libsox-dev ffmpeg

# Instalar Python libs
pip install sounddevice scipy numpy pygame edge-tts
```

### macOS

```bash
brew install portaudio sox ffmpeg
pip install sounddevice scipy numpy pygame edge-tts
```

### Windows

```bash
# Instalar ffmpeg desde https://ffmpeg.org/download.html
pip install sounddevice scipy numpy pygame edge-tts
```

---

## 🚀 Uso

```bash
# 1. Clonar el repo
git clone https://github.com/vimudevsbot/vimu-jarvis.git
cd vimu-jarvis

# 2. Colocar tu archivo de música
#    (MP3, OGG, o WAV — nombre: music.mp3 o cambia MUSIC_FILE en jarvis_clap.py)
cp /ruta/tu-cancion.mp3 music.mp3

# 3. Ejecutar
python3 jarvis_clap.py
```

**Detecta 2 aplausos → reproduce el saludo + música → cooldown 10s → vuelve a escuchar**

---

## ⚙️ Configuración

Editar las variables al inicio de `jarvis_clap.py`:

| Variable | Default | Descripción |
|---|---|---|
| `CLAP_THRESHOLD` | `0.40` | Sensibilidad del micrófono (0–1) |
| `CLAP_COUNT_TARGET` | `2` | Aplausos necesarios |
| `CLAP_MIN_INTERVAL` | `0.30` | Segundos mínimos entre aplausos |
| `COOLDOWN_SECONDS` | `10` | Segundos de espera antes de volver a escuchar |
| `MUSIC_FILE` | `music.mp3` | Archivo de música |
| `GREETING_TXT` | *"Buenos días, Villegas..."* | Texto del saludo |
| `VOICE` | `es-ES-AlvaroNeural` | Voz TTS |

### Voces disponibles (edge-tts)

```python
VOICE = "es-ES-AlvaroNeural"  # Español neutro (Castellano) ← default
VOICE = "es-AR-TomasNeural"   # Español argentino
VOICE = "es-CL-CatalinaNeural" # Español chileno
VOICE = "es-MX-DaliaNeural"    # Español mexicano
VOICE = "en-US-ChristopherNeural"  # Inglés (US)
```

---

## 🎵 Cambiar la música

El archivo de música se puede bajar de YouTube usando **Videos Victor**:

👉 https://github.com/vimudevsbot/videos-victor-descargador

```bash
# 1. Descarga el video de YouTube
python app.py
# 2. En tu navegador: http://localhost:5000
# 3. Pega la URL del video → descarga MP4
# 4. Convierte a MP3:
ffmpeg -i video.mp4 -vn -acodec libmp3lame -q:a 2 music.mp3
```

---

## 🏗️ Arquitectura

```
jarvis_clap.py          ← Script principal (single-file)
├── sounddevice          ← Captura de audio del micrófono
├── scipy                ← Procesamiento de señal (RMS)
├── edge-tts             ← TTS neuronal (Microsoft Edge)
├── pygame               ← Reproducción de audio
└── sox / ffmpeg         ← Conversión de formatos
```

---

## 📋 Notas

- Requiere **micrófono** (no funciona en servidores headless)
- En **Raspberry Pi** funciona perfectamente con el micrófono incorporado
- El script usa **energy-based detection** — aplausos fuertes funcionan mejor
- Si el micrófono no detecta aplausos, baja el `CLAP_THRESHOLD` a `0.25`

---

## 🤖 VIMU DEVS

Desarrollado por **VIMU DEVS SpA** — Valparaíso, Chile

> ¿Quieres un asistente JARVIS personalizado para tu negocio? Contáctanos.
