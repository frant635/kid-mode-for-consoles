# Modo kid for consoles

Convierte una consola retro barata en algo que un niño puede usar solo: **enciende, ve carátulas, juega y vuelve a las carátulas**. Sin menús de sistemas, ajustes ni aplicaciones que lo confundan o desconfiguren la consola.

[English](README.md) · **Español**

| Consola | Cómo funciona | Estado |
|---|---|---|
| **J36 Ultra** (Android 5.1, placa K1001P95) | Aplicación propia que sustituye al menú de inicio | Probado en una consola |
| **R36S** (ArkOS) | Tema y ajustes de EmulationStation y RetroArch | Usado en una consola; pruebas automáticas solo en simulación |

Otros modelos, aunque se parezcan por fuera, pueden llevar otro sistema. **Comprueba el tuyo antes de instalar nada.**

> **Este proyecto no incluye juegos, BIOS ni carátulas.** Usa juegos que tengas derecho a usar. Haz una copia de tu tarjeta antes de empezar. Lo usas bajo tu responsabilidad.

## J36 Ultra

### Qué hace
- **A** abre el juego. **Start 2 segundos** vuelve a las carátulas.
- Durante el juego bloquea los botones que abren el menú del emulador.
- Si aparece una pantalla ajena (ajustes, menú de fábrica), vuelve a las carátulas.
- Guarda las partidas del cartucho cada segundo.
- **Acceso de adulto:** en las carátulas, mantén **L1 + R1** y pulsa **↑ ↑ ↓ ↓**.

### Instalar
Necesitas un ordenador con [adb](https://developer.android.com/tools/releases/platform-tools), Python 3 y un JDK 17. Para compilar hacen falta también las `build-tools` 30.0.3 y la plataforma 22 del SDK de Android.

1. En la consola, activa las opciones de desarrollador y la depuración. La nuestra la aceptaba por wifi, en el puerto 5555.
2. Abre un juego cualquiera desde el menú original y ciérralo. Así el emulador crea su configuración.
3. Compila:
   ```bash
   cd j36-ultra
   JAVA_HOME=… BUILD_TOOLS=…/build-tools/30.0.3 ANDROID_JAR=…/android-22/android.jar CLAVE=~/modo-kid.jks ./compilar/compilar.sh
   ```
   Guarda bien `modo-kid.jks`: sin esa clave no podrás actualizar la aplicación, solo desinstalarla y volver a instalarla.
4. Escribe un `juegos.txt` con un juego por línea, en el orden en que deben salir. Usa las carpetas de `games/` de la tarjeta:
   ```
   snes/Mi juego.sfc
   gb/Otro juego.gb
   ```
   Sistemas admitidos: `nes snes gb gbc gba md gg ps1 arcade`.
5. Con la tarjeta en el ordenador, crea la lista y descarga las carátulas:
   ```bash
   python3 tarjeta/lista.py /ruta/de/la/tarjeta juegos.txt
   python3 tarjeta/caratulas.py juegos.txt caratulas
   ```
   `lista.py` no mueve ni borra juegos, y deja una copia de la lista anterior.
6. Pon la tarjeta en la consola e instala (este script todavía no se ha probado en una consola; durante el desarrollo se instaló con las herramientas de `adb/`):
   ```bash
   CONSOLA=192.168.x.x ./compilar/instalar.sh caratulas
   ```
7. En la consola elige **Modo kid** y **Siempre**. Reiníciala y comprueba que arranca en las carátulas.

`compilar/probar.sh` pulsa los botones de verdad y comprueba el ciclo completo. No lo uses mientras alguien juega.

### Quitarlo
```bash
adb connect 192.168.x.x:5555
adb shell pm uninstall peque.kid
```
Vuelve el menú original. Las partidas quedan en `Android/data/com.xugame.gameconsole/files/partidas`, y la configuración anterior del emulador, en `retroarch.cfg.original`, en la carpeta de al lado.

### Privacidad y permisos
La aplicación no pide acceso a internet y no guarda ni envía lo que se pulsa. Usa el servicio de accesibilidad solo para filtrar botones y vigilar qué pantalla está delante. `WRITE_SECURE_SETTINGS` le permite volver a activar ese filtro si se apaga.

Si dejas la depuración por wifi activada, usa la consola solo en redes de confianza.

### Problemas conocidos
- **Game Boy Color y Game Boy Advance:** Pokémon Crystal y Golden Sun seguían en negro a los 17 segundos. Falta saber si es un fallo o una introducción lenta.
- **PS1:** en una prueba el juego volvió a las carátulas. Causa sin confirmar.
- **Sin probar:** sacar la tarjeta con la consola encendida, y la recuperación tras un cierre inesperado.
- **Batería:** nuestra unidad casi no cargaba encendida. Cárgala apagada.

## R36S (ArkOS)

1. Escribe `juegos.txt` con `carpeta/archivo|Nombre visible`, por ejemplo `nes/juego.zip|Mi juego`.
2. Prepara la tarjeta de juegos (partición `EASYROMS`):
   ```bash
   python3 r36s/preparar_tarjeta.py /ruta/EASYROMS juegos.txt
   ```
   Cambia los favoritos por los de tu lista. No mueve juegos y deja una copia de cada `gamelist.xml`.
3. Añade las carátulas a cada `gamelist.xml`, por ejemplo con el buscador de ArkOS.
4. En la consola abre **Ports → 000 PULSA A PARA PREPARAR LA CONSOLA**. Se reinicia sola en modo niño.

Para salir de un juego, mantén **Start 2 segundos**.

**Volver al modo normal:** copia `_peque/Restaurar modo normal.sh` a `ports/` y ábrelo desde la consola. Devuelve la configuración que había antes de instalar.

## Colaborar

Lee [CONTRIBUTING.md](CONTRIBUTING.md). Lo que más ayuda: probar otras consolas y aclarar los problemas conocidos.

## Autoría

Creado por [frant635](https://github.com/frant635), con Claude (Anthropic) como coautor del código y la documentación.

## Licencia

Código bajo licencia [MIT](LICENSE). No está afiliado a los fabricantes de las consolas ni a los dueños de los juegos.
