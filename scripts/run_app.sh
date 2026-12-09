#!/bin/bash
# One-shot setup + start for a fresh BITS Prayogshala (Runpod) lab.
# Usage: bash /workspace/run_app.sh
# Safe to re-run: it only restarts Jupyter when the proxy isn't loaded yet.

# ---- EDIT THESE TWO LINES ---------------------------------------------------
REPO_URL="https://github.com/2025aa05012devvissuvamsi/bits-wilp-sem3-conv-ai-group-86-assignment-1.git"
APP_FILE="app.py"
# -----------------------------------------------------------------------------

REPO_DIR="/workspace/bits-wilp-sem3-conv-ai-group-86-assignment-1"
PORT=8501
LOG=/workspace/streamlit.log

echo "==> 1/5 Getting code"
if [ ! -d "$REPO_DIR/.git" ]; then
  git clone "$REPO_URL" "$REPO_DIR" || { echo "git clone failed. Check REPO_URL at the top of this script."; exit 1; }
else
  echo "Repo already present, skipping clone (run 'git pull' yourself to update)."
fi
cd "$REPO_DIR" || exit 1

echo "==> 2/5 Installing packages (python3 -m pip)"
python3 -m pip install -q --break-system-packages -r requirements.txt streamlit jupyter-server-proxy \
  || { echo "pip install failed. Re-run without -q to see the error."; exit 1; }

echo "==> 3/5 Starting Streamlit on port $PORT"
pkill -f "streamlit run" 2>/dev/null; sleep 2
setsid nohup python3 -m streamlit run "$APP_FILE" --server.port $PORT --server.address 0.0.0.0 \
  --server.headless true > "$LOG" 2>&1 &

for i in $(seq 1 20); do
  curl -s -o /dev/null "http://127.0.0.1:$PORT/_stcore/health" && break
  sleep 1
done
if curl -s -o /dev/null "http://127.0.0.1:$PORT/_stcore/health"; then
  echo "Streamlit is up."
else
  echo "Streamlit did not come up. Last log lines:"; tail -15 "$LOG"; exit 1
fi

URL="https://${RUNPOD_POD_ID}-8888.proxy.runpod.net/proxy/${PORT}/"

echo "==> 4/5 Checking whether Jupyter has the proxy loaded"
# Jupyter needs a restart if it started BEFORE the proxy package was installed
# (or force it with: bash run_app.sh --restart-jupyter)
JPID=$(pgrep -f 'bin/jupyter-lab' | head -1)
DIST=$(python3 -c "import importlib.metadata as m; print(m.distribution('jupyter-server-proxy')._path)" 2>/dev/null)
NEED_RESTART=0
if [ "$1" = "--restart-jupyter" ]; then
  NEED_RESTART=1
elif [ -n "$JPID" ] && [ -n "$DIST" ] && [ "$(stat -c %Y "$DIST")" -gt "$(stat -c %Y /proc/$JPID)" ]; then
  NEED_RESTART=1
fi
echo
echo "=========================================================="
echo " Pod ID : $RUNPOD_POD_ID"
echo " Open   : $URL"
echo "=========================================================="

if [ "$NEED_RESTART" = "1" ]; then
  if [ -n "$JPID" ]; then
    echo "==> 5/5 Restarting Jupyter to load the proxy."
    echo "This terminal will close. Wait ~20s, refresh the Jupyter tab, then open the URL above."
    cp /proc/$JPID/cmdline /tmp/jl.cmd
    setsid nohup bash -c "sleep 2; kill $JPID; sleep 3; cd /workspace; xargs -0 -a /tmp/jl.cmd env > /tmp/jupyter.log 2>&1" >/dev/null 2>&1 &
  else
    echo "Could not find the Jupyter process; ask the lab admin to restart Jupyter."
  fi
else
  echo "==> 5/5 Proxy already loaded, no Jupyter restart needed."
fi