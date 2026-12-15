#!/usr/bin/env python3
import base64
import os
import subprocess
import time

DIR = "/home/2asird/.gemini/antigravity/scratch/lab-openvpn-vm"
SSH_CFG = os.path.join(DIR, "ssh_config")
CAPS = os.path.join(DIR, "capturas")
os.makedirs(CAPS, exist_ok=True)


def vssh(host: str, cmd: str, check: bool = False):
    p = subprocess.run(
        ["ssh", "-F", SSH_CFG, "-o", "LogLevel=ERROR", host, cmd],
        capture_output=True,
        text=True,
    )
    if check and p.returncode != 0:
        raise RuntimeError(f"vssh {host} failed:\n{cmd}\nOUT:{p.stdout}\nERR:{p.stderr}")
    return (p.stdout + p.stderr).strip(), p.returncode


def vscp_from_pc(remote_path: str, local_path: str):
    subprocess.run(
        ["scp", "-F", SSH_CFG, "-o", "LogLevel=ERROR", f"pc:{remote_path}", local_path],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def ensure_x11():
    vssh("pc", """sudo -u 2asird bash -c '
      pgrep -x Xvfb >/dev/null || (nohup Xvfb :99 -screen 0 1120x680x24 >/tmp/xvfb.log 2>&1 </dev/null & sleep 1)
      pgrep -x openbox >/dev/null || (DISPLAY=:99 nohup openbox >/tmp/openbox.log 2>&1 </dev/null & sleep 1)
      DISPLAY=:99 xsetroot -solid "#2e3440"
    '""", check=True)


def capture_terminal_real(title: str, commands_script: str, out_filename: str, geometry: str = "122x34+20+16"):
    ensure_x11()
    b64 = base64.b64encode(commands_script.encode("utf-8")).decode("ascii")
    remote_png = f"/tmp/{out_filename}"
    wrapper = f"""sudo -u 2asird bash -c '
      rm -f /tmp/term_done {remote_png}
      pkill -x xfce4-terminal || true
      sleep 0.3
      echo "{b64}" | base64 -d > /tmp/run_term.sh
      chmod +x /tmp/run_term.sh
      cat <<\"WRAP\" > /tmp/term_wrap.sh
#!/usr/bin/env bash
/tmp/run_term.sh
touch /tmp/term_done
sleep 30
WRAP
      chmod +x /tmp/term_wrap.sh
      DISPLAY=:99 nohup xfce4-terminal --title="{title}" --geometry={geometry} -e /tmp/term_wrap.sh >/tmp/term.log 2>&1 </dev/null &
      for i in $(seq 1 90); do
        [ -f /tmp/term_done ] && break
        sleep 0.5
      done
      sleep 0.6
      DISPLAY=:99 scrot -o {remote_png}
      pkill -x xfce4-terminal || true
    '"""
    vssh("pc", wrapper, check=True)
    local_png = os.path.join(CAPS, out_filename)
    vscp_from_pc(remote_png, local_png)
    return local_png
