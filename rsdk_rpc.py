import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pypresence import Presence

CLIENT_ID = "YOUR_CLIENT_ID_HERE"  # Replace with your Discord Application ID
STATE_FILE = "/tmp/rsdk_state.json"
CONFIG_DIR = os.path.expanduser("~/.config/rsdk_rpc")
CONFIG_FILE = os.path.join(CONFIG_DIR, "config.json")

# Tiempo mínimo entre actualizaciones enviadas a Discord (segundos)
DISCORD_COOLDOWN = 10.0

# Segundos que debe quedar congelado minutes:seconds en una etapa para considerar pausa
# (4.0 evita que el túnel del tiempo / warp a Past o Future dispare "Paused")
PAUSED_FREEZE_SECONDS = 4.0

# Duración en segundos para la cuenta regresiva en Time Attack.
TIME_ATTACK_LIMITS = {
    "default": 300,
}

ZONE_MAP = {
    "R1": "Palmtree Panic",
    "R3": "Collision Chaos",
    "R4": "Tidal Tempest",
    "R5": "Quartz Quadrant",
    "R6": "Wacky Workbench",
    "R7": "Stardust Speedway",
    "R8": "Metallic Madness",
}

ERA_MAP = {
    "A": ("C - Present", "present_tag", "Present (Current)"),
    "B": ("P - Past", "past_tag", "Past"),
    "C": ("F - Good Future", "future_tag", "Good Future"),
    "D": ("F - Bad Future", "future_tag", "Bad Future"),
}

PAUSED_STAGE_MODE = None


def get_bundled_so_path() -> str | None:
    """Devuelve la ruta de rsdk_reader.so (dentro del bundle de PyInstaller o local)."""
    candidates = []
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        candidates.append(os.path.join(sys._MEIPASS, "rsdk_reader.so"))
    candidates.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "rsdk_reader.so"))

    for path in candidates:
        if os.path.isfile(path):
            return path
    return None


def show_error_dialog(message: str, title: str = "Ejecutable inválido") -> None:
    """Muestra una ventana de error (tkinter, zenity o consola)."""
    try:
        import tkinter as tk
        from tkinter import messagebox

        root = tk.Tk()
        root.withdraw()
        root.attributes("-topmost", True)
        messagebox.showerror(title, message, parent=root)
        root.destroy()
        return
    except Exception:
        pass

    if shutil.which("zenity"):
        try:
            subprocess.run(
                ["zenity", "--error", f"--title={title}", f"--text={message}"],
                check=False,
            )
            return
        except Exception:
            pass

    print(f"[ERROR] {title}: {message}")


def is_elf_binary(path: str) -> bool:
    """Verifica por magic bytes que el archivo sea un ejecutable ELF de Linux."""
    try:
        with open(path, "rb") as f:
            return f.read(4) == b"\x7fELF"
    except OSError:
        return False


def has_data_rsdk(game_dir: str) -> bool:
    """Comprueba si en la carpeta del ejecutable existe Data.rsdk (sin importar mayúsculas/minúsculas)."""
    try:
        for entry in os.listdir(game_dir):
            if entry.lower() == "data.rsdk" and os.path.isfile(os.path.join(game_dir, entry)):
                return True
    except OSError:
        pass
    return False


def validate_rsdk_binary(path: str) -> tuple[bool, str]:
    """Valida que la ruta sea un ejecutable RSDKv3 válido y no el propio RPC."""
    if not path:
        return False, "No se seleccionó ningún archivo."

    chosen = os.path.abspath(path)
    self_path = os.path.abspath(sys.argv[0])
    exe_path = os.path.abspath(sys.executable) if getattr(sys, "frozen", False) else ""

    if not os.path.isfile(chosen):
        return False, f"El archivo no existe:\n{chosen}"

    if chosen == self_path or (exe_path and chosen == exe_path) or os.path.basename(chosen).lower().startswith("soniccd_rpc"):
        return False, "Seleccionaste el propio ejecutable del RPC.\nElige el binario del juego (RSDKv3)."

    if not os.access(chosen, os.X_OK):
        return False, f"El archivo no tiene permiso de ejecución (+x):\n{chosen}"

    if not is_elf_binary(chosen):
        return False, f"El archivo seleccionado no es un ejecutable válido de Linux:\n{chosen}"

    game_dir = os.path.dirname(chosen)
    if not has_data_rsdk(game_dir):
        return (
            False,
            f"No se encontró Data.rsdk en la carpeta del juego:\n{game_dir}\n\n"
            "Asegúrate de seleccionar el ejecutable de RSDKv3 dentro de su carpeta.",
        )

    return True, ""


def load_saved_binary() -> str | None:
    if not os.path.isfile(CONFIG_FILE):
        return None
    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        exe_path = str(data.get("rsdk_binary", "")).strip()
        is_valid, _ = validate_rsdk_binary(exe_path)
        if is_valid:
            return os.path.abspath(exe_path)
    except (OSError, json.JSONDecodeError):
        pass
    return None


def save_binary_path(exe_path: str) -> None:
    os.makedirs(CONFIG_DIR, exist_ok=True)
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump({"rsdk_binary": os.path.abspath(exe_path)}, f, indent=2)


def pick_rsdk_binary() -> str | None:
    """Abre un selector para elegir el ejecutable de RSDKv3 (con cualquier nombre)."""
    # 1. Intentar diálogo gráfico con tkinter
    try:
        import tkinter as tk
        from tkinter import filedialog

        root = tk.Tk()
        root.withdraw()
        root.attributes("-topmost", True)
        selected = filedialog.askopenfilename(
            title="Selecciona el ejecutable de Sonic CD (RSDKv3)",
            initialdir=os.path.expanduser("~"),
        )
        root.destroy()
        if selected:
            return selected
        return None
    except Exception:
        pass

    # 2. Respaldo con zenity si está disponible
    if shutil.which("zenity"):
        try:
            res = subprocess.run(
                ["zenity", "--file-selection", "--title=Selecciona el ejecutable de RSDKv3"],
                capture_output=True,
                text=True,
                check=False,
            )
            chosen = res.stdout.strip()
            if res.returncode == 0 and chosen:
                return chosen
            return None
        except Exception:
            pass

    # 3. Respaldo por terminal
    try:
        typed = input("Ruta del ejecutable de RSDKv3: ").strip().strip("'\"")
        return typed or None
    except EOFError:
        return None


def ensure_rsdk_binary(force_select: bool = False) -> str:
    if not force_select:
        saved = load_saved_binary()
        if saved:
            return saved

    while True:
        chosen = pick_rsdk_binary()
        if not chosen:
            print("No se seleccionó ningún ejecutable. Saliendo...")
            sys.exit(1)

        chosen = os.path.abspath(chosen)
        is_valid, error_msg = validate_rsdk_binary(chosen)
        if not is_valid:
            show_error_dialog(error_msg)
            continue

        save_binary_path(chosen)
        return chosen


def launch_rsdk_with_preload(rsdk_exe: str, runtime_dir: str) -> subprocess.Popen:
    """Extrae rsdk_reader.so si hace falta y lanza RSDKv3 con LD_PRELOAD."""
    bundled_so = get_bundled_so_path()
    env = os.environ.copy()

    if bundled_so:
        target_so = os.path.join(runtime_dir, "rsdk_reader.so")
        shutil.copy2(bundled_so, target_so)
        os.chmod(target_so, 0o755)
        existing_preload = env.get("LD_PRELOAD", "").strip()
        env["LD_PRELOAD"] = f"{target_so}:{existing_preload}" if existing_preload else target_so
    else:
        print("Aviso: no se encontró rsdk_reader.so embebido; se lanzará sin LD_PRELOAD.")

    game_dir = os.path.dirname(rsdk_exe)
    return subprocess.Popen([rsdk_exe], cwd=game_dir, env=env)


def read_game_snapshot():
    if not os.path.exists(STATE_FILE):
        return None
    try:
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        return {
            "folder": str(data.get("folder", "")).strip(),
            "act_id": int(data.get("act_id", 0)),
            "stage_list_pos": int(data.get("stage_list_pos", 0)),
            "active_stage_list": int(data.get("active_stage_list", 0)),
            "minutes": int(data.get("minutes", 0)),
            "seconds": int(data.get("seconds", 0)),
            "stage_mode": int(data.get("stage_mode", 0)),
        }
    except (OSError, json.JSONDecodeError, ValueError):
        return None


def get_time_attack_duration(folder: str) -> int:
    upper = folder.upper()
    if upper in TIME_ATTACK_LIMITS:
        return int(TIME_ATTACK_LIMITS[upper])
    return int(TIME_ATTACK_LIMITS.get("default", 300))


def map_snapshot_to_rpc(
    snap: dict,
    is_paused: bool = False,
    in_time_attack: bool = False,
    ta_end_ts: int | None = None,
) -> dict:
    folder = snap["folder"]
    folder_low = folder.lower()
    act_id = snap["act_id"]
    prefix = folder[:2].upper()

    if folder_low == "dagdn":
        return {
            "details": "Main Menu",
            "state": "Listening in D.A Garden",
            "large_image": "sonic_cd",
            "large_text": "Sonic CD",
            "small_image": "da_garden",
            "small_text": "D.A. Garden",
            "use_countdown": False,
            "end_ts": None,
        }

    if folder_low.startswith("tattack"):
        return {
            "details": "Main Menu",
            "state": "In Time Attack",
            "large_image": "sonic_cd",
            "large_text": "Sonic CD",
            "small_image": "present_tag",
            "small_text": "Time Attack",
            "use_countdown": False,
            "end_ts": None,
        }

    if folder_low == "secrets":
        return {
            "details": "Extras & Secrets",
            "state": "Sonic CD",
            "large_image": "sonic_cd",
            "large_text": "Sonic CD",
            "small_image": "present_tag",
            "small_text": "Secrets",
            "use_countdown": False,
            "end_ts": None,
        }

    if folder_low == "help":
        return {
            "details": "Help",
            "state": "Sonic CD",
            "large_image": "sonic_cd",
            "large_text": "Sonic CD",
            "small_image": "present_tag",
            "small_text": "Help",
            "use_countdown": False,
            "end_ts": None,
        }

    if prefix == "SS":
        stage_num = folder[2:] or str(act_id if act_id > 0 else 1)
        if is_paused:
            state = "Paused"
        elif in_time_attack:
            state = "In Time Attack"
        else:
            state = "Catching UFO's"

        use_cd = bool(in_time_attack and not is_paused and ta_end_ts is not None)

        return {
            "details": f"Special Stage {stage_num}",
            "state": state,
            "large_image": "sonic_cd",
            "large_text": "Sonic CD",
            "small_image": "special_stage",
            "small_text": "Time Attack" if in_time_attack else ("Paused" if is_paused else "Catching UFO's"),
            "use_countdown": use_cd,
            "end_ts": ta_end_ts if use_cd else None,
        }

    if prefix in ZONE_MAP and len(folder) >= 4:
        zone_name = ZONE_MAP[prefix]
        era_key = folder[-1].upper()
        state, small_img, small_txt = ERA_MAP.get(
            era_key, ("C - Present", "present_tag", "Present (Current)")
        )
        zone_num = act_id if act_id > 0 else 1

        if is_paused:
            state = "Paused"
        elif in_time_attack:
            state = "In Time Attack"

        use_cd = bool(in_time_attack and not is_paused and ta_end_ts is not None)

        return {
            "details": f"{zone_name} - Zone {zone_num}",
            "state": state,
            "large_image": "sonic_cd",
            "large_text": "Sonic CD",
            "small_image": small_img,
            "small_text": small_txt,
            "use_countdown": use_cd,
            "end_ts": ta_end_ts if use_cd else None,
        }

    if "menu" in folder_low:
        return {
            "details": "Main Menu",
            "state": "Sonic CD",
            "large_image": "sonic_cd",
            "large_text": "Sonic CD",
            "small_image": "present_tag",
            "small_text": "Present (Current)",
            "use_countdown": False,
            "end_ts": None,
        }

    if folder == "" and snap["stage_mode"] == 0:
        return {
            "details": "Dev Menu",
            "state": "Selecting Stage",
            "large_image": "sonic_cd",
            "large_text": "Sonic CD",
            "small_image": "present_tag",
            "small_text": "Dev Menu",
            "use_countdown": False,
            "end_ts": None,
        }

    return {
        "details": "Title Screen",
        "state": "Sonic CD",
        "large_image": "sonic_cd",
        "large_text": "Sonic CD",
        "small_image": "present_tag",
        "small_text": "Present (Current)",
        "use_countdown": False,
        "end_ts": None,
    }


def make_key(info: dict) -> tuple:
    return (
        info["details"],
        info["state"],
        info["large_image"],
        info["small_image"],
        info["small_text"],
        info["use_countdown"],
        info["end_ts"],
    )


def build_rpc_payload(info: dict, start_ts: int) -> dict:
    payload = {
        "details": info["details"],
        "state": info["state"],
        "large_image": info["large_image"],
        "large_text": info["large_text"],
        "small_image": info["small_image"],
        "small_text": info["small_text"],
    }
    if info["use_countdown"] and info["end_ts"] is not None:
        payload["end"] = int(info["end_ts"])
    else:
        payload["start"] = start_ts
    return payload


def run(debug: bool = False, dry_run: bool = False, force_select: bool = False, no_launch: bool = False):
    rsdk_exe = ensure_rsdk_binary(force_select=force_select)
    runtime_dir = tempfile.mkdtemp(prefix="rsdk_rpc_")
    game_proc = None

    if not no_launch:
        print(f"Lanzando: {rsdk_exe}")
        game_proc = launch_rsdk_with_preload(rsdk_exe, runtime_dir)

    rpc = None
    if not dry_run:
        rpc = Presence(CLIENT_ID)
        rpc.connect()

    start_ts = int(time.time())
    last_sent_key = None
    last_send_time = 0.0

    last_game_time = None
    last_game_time_change = time.monotonic()
    in_time_attack = False
    ta_active_stage = None
    ta_end_ts = None

    print("Esperando datos desde /tmp/rsdk_state.json...")
    try:
        while True:
            if game_proc is not None and game_proc.poll() is not None:
                print("El juego se cerró. Finalizando RPC...")
                break

            now = time.monotonic()
            snap = read_game_snapshot()
            if not snap:
                time.sleep(0.5)
                continue

            folder = snap["folder"]
            folder_low = folder.lower()
            prefix = folder[:2].upper()
            in_playable_stage = (prefix in ZONE_MAP and len(folder) >= 4) or (prefix == "SS")

            if folder_low.startswith("tattack"):
                in_time_attack = True
                ta_active_stage = None
                ta_end_ts = None
            elif folder_low in ("title", "menu", "dagdn", "secrets", "help"):
                in_time_attack = False
                ta_active_stage = None
                ta_end_ts = None

            cur_game_time = (folder, snap["act_id"], snap["minutes"], snap["seconds"])
            if cur_game_time != last_game_time:
                last_game_time = cur_game_time
                last_game_time_change = now

            if PAUSED_STAGE_MODE is not None:
                is_paused = in_playable_stage and (snap["stage_mode"] == PAUSED_STAGE_MODE)
            else:
                is_paused = in_playable_stage and ((now - last_game_time_change) >= PAUSED_FREEZE_SECONDS)

            if in_time_attack and in_playable_stage:
                stage_sig = (folder.upper(), snap["act_id"])
                if stage_sig != ta_active_stage:
                    ta_active_stage = stage_sig
                    duration_sec = get_time_attack_duration(folder)
                    ta_end_ts = int(time.time()) + duration_sec
            else:
                ta_active_stage = None
                ta_end_ts = None

            info = map_snapshot_to_rpc(
                snap,
                is_paused=is_paused,
                in_time_attack=in_time_attack,
                ta_end_ts=ta_end_ts,
            )
            key = make_key(info)

            if debug:
                print(
                    f"RAW -> folder={folder!r} act_id={snap['act_id']} "
                    f"list={snap['active_stage_list']} pos={snap['stage_list_pos']} "
                    f"time={snap['minutes']}:{snap['seconds']:02d} mode={snap['stage_mode']} "
                    f"paused={is_paused} time_attack={in_time_attack} end={info['end_ts']}"
                )

            if key != last_sent_key:
                elapsed = now - last_send_time
                if elapsed >= DISCORD_COOLDOWN or last_sent_key is None:
                    payload = build_rpc_payload(info, start_ts)
                    if not dry_run and rpc is not None:
                        rpc.update(**payload)
                    last_sent_key = key
                    last_send_time = now
                    print("RPC ->", payload)
                elif debug:
                    wait_left = DISCORD_COOLDOWN - elapsed
                    print(f"WAIT -> cambio pendiente ({wait_left:.1f}s para refrescar Discord)")

            time.sleep(0.5)
    except KeyboardInterrupt:
        print("\nDeteniendo...")
    finally:
        if game_proc is not None and game_proc.poll() is None:
            game_proc.terminate()
        if rpc is not None:
            try:
                rpc.clear()
                rpc.close()
            except Exception:
                pass
        shutil.rmtree(runtime_dir, ignore_errors=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--debug", action="store_true", help="Imprime variables crudas de memoria")
    parser.add_argument("--dry-run", action="store_true", help="No envía a Discord, solo lee memoria")
    parser.add_argument("--select", action="store_true", help="Vuelve a seleccionar el ejecutable de RSDKv3")
    parser.add_argument("--no-launch", action="store_true", help="No lanza el juego, solo corre el RPC")
    args = parser.parse_args()
    run(
        debug=args.debug,
        dry_run=args.dry_run,
        force_select=args.select,
        no_launch=args.no_launch,
    )
