#!/usr/bin/env bash
set -u

GAME_DIR="$HOME/Documentos/apps/Sonic CD"
cd "$GAME_DIR" || exit 1

# Limpia estado previo para no leer datos viejos
rm -f /tmp/rsdk_state.json

# Activa el entorno virtual si existe
if [ -f ".venv/bin/activate" ]; then
    source ".venv/bin/activate"
fi

# Inicia RSDKv3 en segundo plano con LD_PRELOAD
LD_PRELOAD=./rsdk_reader.so ./RSDKv3 >/dev/null 2>&1 &
GAME_PID=$!

# Si cierras con Ctrl+C o al terminar el script, cierra ambos procesos
cleanup() {
    kill "$RPC_PID" 2>/dev/null
    kill "$GAME_PID" 2>/dev/null
}
trap cleanup INT TERM EXIT

# Inicia el RPC en segundo plano (puedes pasar --debug al script si quieres verlo)
python rsdk_rpc.py "$@" &
RPC_PID=$!

echo "Sonic CD (PID $GAME_PID) + Discord RPC (PID $RPC_PID) iniciados."
echo "Cierra el juego o presiona Ctrl+C para salir."

# Espera a que se cierre el juego; al cerrarlo, cleanup() apaga el RPC
wait "$GAME_PID"
