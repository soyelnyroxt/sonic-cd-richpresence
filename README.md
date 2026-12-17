<div align="center">

<img src="icons_forgithub/sonicpc.png" alt="Sonic CD Icon" width="96" />

# sonic-cd-richpresence

**Discord Rich Presence integration for Sonic CD using RSDKv3 (Windows / Linux)**

</div>

---

## Discord Preview

| Past | Present | Future |
| :---: | :---: | :---: |
| <img src="icons_forgithub/pasttest.jpg" alt="Past RPC Test" width="260" /> | <img src="icons_forgithub/present_test.jpg" alt="Present RPC Test" width="260" /> | <img src="icons_forgithub/futuretest.jpg" alt="Future RPC Test" width="260" /> |

---

## About the Project

**Discord Rich Presence** integration for **Sonic CD (RSDKv3)**, designed to display your in-game activity on your Discord profile with planned support for **Linux** and **Windows**.

* **Linux:** The source code and usage/build instructions are **open source** (under the MIT license).
* **Windows:** Currently **not open source** (kept closed/in development for the time being; Windows instructions will be published once the code is opened).

---

## How `large_image` and `small_image` Work

Discord Rich Presence allows displaying two visual layers at the same time: a large main image (`large_image`) and a secondary icon overlaid in the bottom-right corner (`small_image`). Here is how the files in `icons_forgithub/` and their tags in the Discord Developer Portal are mapped:

| Icon | File | Discord RPC Field | Tag (Asset Key) | How It Works |
| :--- | :--- | :--- | :--- | :--- |
| <img src="icons_forgithub/sonicpc.png" alt="Sonic PC Icon" width="48" /> | `icons_forgithub/sonicpc.png` | `large_image` | `sonic_cd` | Main game image when active in the menu or general screen. |
| <img src="icons_forgithub/dagarden.png" alt="Da Garden Icon" width="48" /> | `icons_forgithub/dagarden.png` | `small_image` | `da_garden` | Replaces the main image when the state changes to Da Garden. |
| <img src="icons_forgithub/ufo.png" alt="UFO Icon" width="48" /> | `icons_forgithub/ufo.png` | `small_image` | `special_stage` | Replaces the main image during the Special Stage. |
| <img src="icons_forgithub/past_tag.png" alt="Past Tag Icon" width="48" /> | `icons_forgithub/past_tag.png` | `small_image` | `past_tag` | Overlays in the bottom-right corner on top of `large_image` to indicate the *Past* time period. |
| <img src="icons_forgithub/present_tag.png" alt="Present Tag Icon" width="48" /> | `icons_forgithub/present_tag.png` | `small_image` | `present_tag` | Overlays in the bottom-right corner on top of `large_image` to indicate the *Present* time period. |
| <img src="icons_forgithub/future_tag.png" alt="Future Tag Icon" width="48" /> | `icons_forgithub/future_tag.png` | `small_image` | `future_tag` | Overlays in the bottom-right corner on top of `large_image` to indicate the *Future* time period. |

> **Note:** The tags you upload in the **Discord Developer Portal** (*Rich Presence → Art Assets*) must match exactly the ones your script sends in `large_image` and `small_image` (for example: `large_image="sonicpc"`, `small_image="future_tag"`).

---

## Open Source Instructions (Linux)

The **Linux** component is open source and you can run or compile it locally:

1. **Clone the repository:**
   ```bash
   git clone https://github.com/soyelnyroxt/sonic-cd-richpresence.git
   cd sonic-cd-richpresence
   ```
2. **Install the Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
   *(If you don't have a `requirements.txt` yet, install the necessary libraries such as `pypresence` and `psutil` with `pip install pypresence psutil`.)*
3. **Run the script or compile it:**
   * Run directly:
     ```bash
     python3 rsdk_rpc_linux.py
     ```
   * Compile binary with PyInstaller (optional):
     ```bash
     pip install pyinstaller
     pyinstaller --onefile --name sonic-cd-rpc-linux rsdk_rpc_linux.py
     ```
4. **Configure your assets in the Discord Developer Portal:**
   * Create or open your application in the Discord Developer Portal and upload the images from `icons_forgithub/` with the key names expected by your script.

> **Note about Windows:** The **Windows** version is not part of the open source code for now and remains closed while it finishes being prepared.

---

## Credits

* Sonic CD icon (Genesis/PC style) by [I-like-Sonic-91](https://www.deviantart.com/i-like-sonic-91/art/Sonic-CD-PC-Icon-(Genesis-Style)-1004319632).
* Project and maintenance by **soyelnyroxt** (Nyroxt).
