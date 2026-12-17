<div align="center">

<img src="icons_forgithub/sonicpc.png" alt="Sonic CD Icon" width="96" />

# sonic-cd-richpresence

**Discord Rich Presence integration for Sonic CD using RSDKv3 (Windows / Linux)**

</div>

---

## Vista previa en Discord

| Past | Present | Future |
| :---: | :---: | :---: |
| <img src="icons_forgithub/pasttest.jpg" alt="Past RPC Test" width="260" /> | <img src="icons_forgithub/present_test.jpg" alt="Present RPC Test" width="260" /> | <img src="icons_forgithub/futuretest.jpg" alt="Future RPC Test" width="260" /> |

---

## Acerca del proyecto

Integración de **Discord Rich Presence** para **Sonic CD (RSDKv3)**, orientada a mostrar la actividad del juego en tu perfil de Discord con soporte planificado para **Linux** y **Windows**.

* **Linux:** El código fuente y las instrucciones de uso/compilación son **open source** (bajo licencia MIT).
* **Windows:** Actualmente **no es open source** (se mantiene cerrado/en desarrollo por el momento; las instrucciones de Windows se publicarán cuando abra su código).

---

## Cómo funcionan `large_image` y `small_image`

Discord Rich Presence permite mostrar dos capas visuales al mismo tiempo: una imagen principal grande (`large_image`) y un icono secundario superpuesto en la esquina inferior derecha (`small_image`). Así se asignan los archivos de `icons_forgithub/` y sus tags en el Discord Developer Portal:

| Icono | Archivo | Campo en Discord RPC | Tag (Asset Key) | Cómo funciona |
| :--- | :--- | :--- | :--- | :--- |
| <img src="icons_forgithub/sonicpc.png" alt="Sonic PC Icon" width="48" /> | `icons_forgithub/sonicpc.png` | `large_image` | `sonic_cd` | Imagen principal del juego cuando está activo en el menú o en pantalla general. |
| <img src="icons_forgithub/dagarden.png" alt="Da Garden Icon" width="48" /> | `icons_forgithub/dagarden.png` | `small_image` | `da_garden` | Reemplaza la imagen principal cuando el estado cambia a Da Garden. |
| <img src="icons_forgithub/ufo.png" alt="UFO Icon" width="48" /> | `icons_forgithub/ufo.png` | `small_image` | `special_stage` | Reemplaza la imagen principal durante la fase especial (Special Stage). |
| <img src="icons_forgithub/past_tag.png" alt="Past Tag Icon" width="48" /> | `icons_forgithub/past_tag.png` | `small_image` | `past_tag` | Se superpone en la esquina inferior derecha sobre `large_image` para indicar la época *Past*. |
| <img src="icons_forgithub/present_tag.png" alt="Present Tag Icon" width="48" /> | `icons_forgithub/present_tag.png` | `small_image` | `present_tag` | Se superpone en la esquina inferior derecha sobre `large_image` para indicar la época *Present*. |
| <img src="icons_forgithub/future_tag.png" alt="Future Tag Icon" width="48" /> | `icons_forgithub/future_tag.png` | `small_image` | `future_tag` | Se superpone en la esquina inferior derecha sobre `large_image` para indicar la época *Future*. |

> **Nota:** Los tags que subas en el **Discord Developer Portal** (*Rich Presence → Art Assets*) deben coincidir exactamente con los que tu script envía en `large_image` y `small_image` (por ejemplo: `large_image="sonicpc"`, `small_image="future_tag"`).

---

## Instrucciones Open Source (Linux)

El componente de **Linux** es open source y puedes ejecutarlo o compilarlo localmente:

1. **Clona el repositorio:**
   ```bash
   git clone https://github.com/soyelnyroxt/sonic-cd-richpresence.git
   cd sonic-cd-richpresence
   ```
2. **Instala las dependencias de Python:**
   ```bash
   pip install -r requirements.txt
   ```
   *(Si aún no tienes un `requirements.txt`, instala las librerías necesarias como `pypresence` y `psutil` con `pip install pypresence psutil`.)*
3. **Ejecuta el script o compílalo:**
   * Ejecutar directamente:
     ```bash
     python3 rsdk_rpc_linux.py
     ```
   * Compilar binario con PyInstaller (opcional):
     ```bash
     pip install pyinstaller
     pyinstaller --onefile --name sonic-cd-rpc-linux rsdk_rpc_linux.py
     ```
4. **Configura tus assets en Discord Developer Portal:**
   * Crea o abre tu aplicación en el Discord Developer Portal y sube las imágenes de `icons_forgithub/` con los nombres clave que espere tu script.

> **Nota sobre Windows:** La versión de **Windows** no forma parte del código open source por ahora y permanece cerrada mientras se termina de preparar.

---

## Créditos

* Icono de Sonic CD (estilo Genesis/PC) por [I-like-Sonic-91](https://www.deviantart.com/i-like-sonic-91/art/Sonic-CD-PC-Icon-(Genesis-Style)-1004319632).
* Proyecto y mantenimiento por **soyelnyroxt** (Nyroxt).
