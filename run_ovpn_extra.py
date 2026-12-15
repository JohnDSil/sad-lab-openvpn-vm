#!/usr/bin/env python3
import base64
import os
import time
from ovpn_capture import vssh, vscp_from_pc, ensure_x11, capture_terminal_real, CAPS

P_PC = r'\e[1;32m2asird@pc-2asird\e[0m:\e[1;34m~\e[0m$ '
P_DIR = r'\e[1;32m2asird@pc-2asird\e[0m:\e[1;34m~/Descargas/vpnbook-openvpn-ca149\e[0m$ '
P_SRV = r'\e[1;32mubuntu@ssh-tunel-2asird\e[0m:\e[1;34m~\e[0m$ '


def capture_firefox_real(url: str, out_filename: str, wait_sec: int = 7):
    ensure_x11()
    remote_png = f"/tmp/{out_filename}"
    prefs = """
user_pref("browser.shell.checkDefaultBrowser", false);
user_pref("browser.startup.homepage_override.mstone", "ignore");
user_pref("datareporting.policy.dataSubmissionEnabled", false);
user_pref("toolkit.telemetry.reportingpolicy.firstRun", false);
user_pref("browser.aboutwelcome.enabled", false);
user_pref("trailhead.firstrun.didSeeAboutWelcome", true);
user_pref("browser.tabs.warnOnClose", false);
user_pref("browser.sessionstore.resume_from_crash", false);
user_pref("network.proxy.type", 0);
"""
    b64 = base64.b64encode(prefs.encode("utf-8")).decode("ascii")
    cmd = f"""sudo -u 2asird bash -c '
      rm -rf /tmp/ff_prof {remote_png}
      mkdir -p /tmp/ff_prof
      echo "{b64}" | base64 -d > /tmp/ff_prof/user.js
      pkill -x firefox-esr || true
      pkill -x xfce4-terminal || true
      sleep 0.4
      DISPLAY=:99 nohup firefox-esr --no-remote --profile /tmp/ff_prof --width 1060 --height 620 "{url}" >/tmp/ff.log 2>&1 </dev/null &
      sleep {wait_sec}
      DISPLAY=:99 scrot -o {remote_png}
      pkill -x firefox-esr || true
    '"""
    vssh("pc", cmd, check=True)
    local_png = os.path.join(CAPS, out_filename)
    vscp_from_pc(remote_png, local_png)
    return local_png


# 1) Cap 01b: Comparativa de los 4 perfiles .ovpn y etiquetas de certificados (<ca>, <cert>, <key>)
script_01b = f"""#!/usr/bin/env bash
cd ~/Descargas/vpnbook-openvpn-ca149
printf "{P_DIR}grep -H -E '^(proto|remote|dev|cipher|comp-lzo|auth-user-pass)' *.ovpn\\n"
grep -H -E '^(proto|remote|dev|cipher|comp-lzo|auth-user-pass)' *.ovpn | tr -d '\\r'
echo
printf "{P_DIR}grep -n -E '<(/)?(ca|cert|key)>|BEGIN (CERTIFICATE|PRIVATE KEY)' vpnbook-ca149-tcp80.ovpn\\n"
grep -n -E '<(/)?(ca|cert|key)>|BEGIN (CERTIFICATE|PRIVATE KEY)' vpnbook-ca149-tcp80.ovpn | tr -d '\\r'
"""
capture_terminal_real("2asird@pc-2asird: Anatomia y comparativa de los 4 perfiles .ovpn", script_01b, "cap01b_anatomia_ovpn_completo.png")

# 2) Conectar servicio endurecido a VPNBook CA149 para sacar Firefox en Canadá + Diagnóstico Sección 5
vssh("pc", "sudo bash -c 'pkill -9 -x openvpn 2>/dev/null || true; sleep 0.5; ip link delete tun3 2>/dev/null || true; systemctl start openvpn-client@vpnbook-ca149'", check=True)
for _ in range(25):
    out, _ = vssh("pc", "ip a show tun3 >/dev/null 2>&1 && echo OK || echo WAIT")
    if out == "OK":
        break
    time.sleep(1)
time.sleep(2)

# Cap 04b: Firefox ESR real abriendo http://ipinfo.io/json desde Canadá (144.217.253.149)
capture_firefox_real("http://ipinfo.io/json", "cap04b_firefox_ip_canada.png", wait_sec=8)

# Cap 05b: Comandos de diagnóstico de la Sección 5 (ps aux, resolv.conf, ip link, ss)
script_05b = f"""#!/usr/bin/env bash
printf "{P_PC}ps aux | grep -E 'openvpn|PID' | grep -v grep\\n"
ps aux | grep -E 'openvpn|PID' | grep -v grep
echo
printf "{P_PC}ip -br link show && cat /etc/resolv.conf\\n"
ip -br link show
cat /etc/resolv.conf
echo
printf "{P_PC}ss -tnp | grep 144.217.253.149 || sudo ss -tnp | grep 144.217.253.149\\n"
sudo ss -tnp | grep 144.217.253.149 || true
"""
capture_terminal_real("2asird@pc-2asird: Seccion 5 - Diagnostico de procesos, interfaces y socket VPN", script_05b, "cap05b_diagnostico_seccion5.png")

# 3) Cap 09b: Split-tunneling — comparativa de latencia real (1.1.1.1 via Canadá tun3 vs 8.8.8.8 directo España eth0)
vssh("pc", "sudo bash -c 'systemctl stop openvpn-client@vpnbook-ca149; pkill -9 -x openvpn 2>/dev/null || true; sleep 1; ip link delete tun3 2>/dev/null || true; rm -f /tmp/ovpn_split.log; nohup /usr/sbin/openvpn --config /etc/openvpn/client/vpnbook-split.conf --log /tmp/ovpn_split.log >/dev/null 2>&1 </dev/null &'", check=True)
for _ in range(25):
    out, _ = vssh("pc", "sudo grep -q 'Initialization Sequence Completed' /tmp/ovpn_split.log 2>/dev/null && echo OK || echo WAIT")
    if out == "OK":
        break
    time.sleep(1)
time.sleep(2)

script_09b = f"""#!/usr/bin/env bash
printf "{P_PC}# Latencia hacia 1.1.1.1 (enrutado por tun3 -> Canada, ~110-200 ms):\\n"
printf "{P_PC}ping -c 3 1.1.1.1\\n"
ping -c 3 -W 3 1.1.1.1
echo
printf "{P_PC}# Latencia hacia 8.8.8.8 (enrutado directo por eth0 -> Espana, ~15-35 ms):\\n"
printf "{P_PC}ping -c 3 8.8.8.8\\n"
ping -c 3 -W 3 8.8.8.8
"""
capture_terminal_real("2asird@pc-2asird: Ejercicio 17 - Comparativa de latencia Split-Tunneling", script_09b, "cap09b_split_tunnel_latencia.png")
vssh("pc", "sudo bash -c 'pkill -9 -x openvpn 2>/dev/null || true; sleep 0.5; ip link delete tun3 2>/dev/null || true'")

# 4) Cap 10a: PKI Easy-RSA, certificado X.509 y server.conf completo en t1-instancia-a
pki_info, _ = vssh("instancia_a", """sudo bash -c '
  ls -la /etc/openvpn/server/
  echo "--- Certificado del servidor (openssl x509) ---"
  openssl x509 -in /etc/openvpn/server/vpn-server.crt -noout -subject -issuer -dates
  echo "--- /etc/openvpn/server/server.conf ---"
  cat /etc/openvpn/server/server.conf
  echo "--- IP forwarding ---"
  sysctl net.ipv4.ip_forward
'""", check=True)

script_10a = f"""#!/usr/bin/env bash
printf "{P_SRV}sudo ls -la /etc/openvpn/server/ && sudo openssl x509 -in /etc/openvpn/server/vpn-server.crt -noout -subject -issuer -dates\\n"
cat <<'EOF'
{pki_info}
EOF
"""
capture_terminal_real("ubuntu@ssh-tunel-2asird: Ejercicio 18 - PKI Easy-RSA y server.conf", script_10a, "cap10a_ej18_pki_serverconf.png")

print("5 CAPTURAS EXTRA COMPLETADAS OK")
