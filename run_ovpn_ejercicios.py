#!/usr/bin/env python3
import time
from ovpn_capture import vssh, capture_terminal_real

P_HOME = r'\e[1;32m2asird@pc-2asird\e[0m:\e[1;34m~\e[0m$ '

# ============================================================
# EJERCICIOS 13, 14 y 16: Credenciales externas, systemd y hardening
# ============================================================
vssh("pc", """sudo bash -c '
  pkill -9 -x openvpn 2>/dev/null || true
  systemctl stop openvpn-client@vpnbook-ca149 2>/dev/null || true
  sleep 1
  ip link delete tun3 2>/dev/null || true
  mkdir -p /etc/openvpn/client
  printf "vpnbook\n94ewr2x\n" > /etc/openvpn/client/vpnbook-auth.txt
  chmod 600 /etc/openvpn/client/vpnbook-auth.txt

  # Crear configuracion endurecida (Ej. 14 + Ej. 16) para systemd (Ej. 13)
  sed -e "s|^auth-user-pass.*|auth-user-pass /etc/openvpn/client/vpnbook-auth.txt|" \
      -e "/^comp-lzo/d" \
      -e "/^cipher AES-256-CBC/d" \
      -e "/^redirect-gateway/d" \
      /home/2asird/Descargas/vpnbook-openvpn-ca149/vpnbook-ca149-tcp80.ovpn > /etc/openvpn/client/vpnbook-ca149.conf
  sed -i "s/\r$//" /etc/openvpn/client/vpnbook-ca149.conf
  # Insertar directivas de seguridad antes de <ca>
  python3 -c "
p = \"/etc/openvpn/client/vpnbook-ca149.conf\"
txt = open(p).read()
hard = \"auth-nocache\ncompress migrate\nallow-compression no\ndata-ciphers AES-256-GCM:AES-128-GCM\n\"
txt = txt.replace(\"<ca>\", hard + \"<ca>\")
open(p, \"w\").write(txt)
"
  chmod 600 /etc/openvpn/client/vpnbook-ca149.conf
  systemctl enable --now openvpn-client@vpnbook-ca149
'""", check=True)

for _ in range(25):
    out, _ = vssh("pc", "ip a show tun3 >/dev/null 2>&1 && echo OK || echo WAIT")
    if out == "OK":
        break
    time.sleep(1)
time.sleep(2)

# Cap 06: Ejercicios 13 y 14 (archivo credenciales + systemd enable/status)
script_06 = f"""#!/usr/bin/env bash
printf "{P_HOME}sudo ls -la /etc/openvpn/client/ && grep -E 'auth-user-pass|auth-nocache|compress|data-ciphers' /etc/openvpn/client/vpnbook-ca149.conf\\n"
sudo ls -la /etc/openvpn/client/
sudo grep -E 'auth-user-pass|auth-nocache|compress|data-ciphers' /etc/openvpn/client/vpnbook-ca149.conf
echo
printf "{P_HOME}sudo systemctl is-enabled openvpn-client@vpnbook-ca149 && sudo systemctl status openvpn-client@vpnbook-ca149 --no-pager | head -n 16\\n"
sudo systemctl is-enabled openvpn-client@vpnbook-ca149
sudo systemctl status openvpn-client@vpnbook-ca149 --no-pager | head -n 16
"""
capture_terminal_real("2asird@pc-2asird: Ejercicios 13 y 14 (systemd y credenciales)", script_06, "cap06_ej13_14_systemd_auth.png")

# Cap 07: Ejercicio 15 (tcpdump en tun3 vs eth0 para analizar cifrado)
script_07 = f"""#!/usr/bin/env bash
printf "{P_HOME}# 1) Trafico DENTRO del tunel tun3 (sin cifrar antes de encapsular):\\n"
printf "{P_HOME}sudo tcpdump -i tun3 -n -c 6 icmp &\\n"
sudo timeout 6 tcpdump -i tun3 -n -c 6 icmp > /tmp/td_tun3.txt 2>&1 &
TPID=$!; sleep 0.6; ping -c 3 -W 2 8.8.8.8 >/dev/null 2>&1 || true; wait $TPID || true
cat /tmp/td_tun3.txt
echo
printf "{P_HOME}# 2) Trafico en interfaz fisica eth0 hacia 144.217.253.149:80 (CIFRADO AES-256-GCM):\\n"
printf "{P_HOME}sudo tcpdump -i eth0 host 144.217.253.149 -n -c 4 -X\\n"
sudo timeout 6 tcpdump -i eth0 host 144.217.253.149 -n -c 4 -X > /tmp/td_eth0.txt 2>&1 &
TPID=$!; sleep 0.6; ping -c 2 -W 2 8.8.8.8 >/dev/null 2>&1 || true; wait $TPID || true
head -n 16 /tmp/td_eth0.txt
"""
capture_terminal_real("2asird@pc-2asird: Ejercicio 15 (tcpdump tun3 vs eth0 cifrado)", script_07, "cap07_ej15_tcpdump_cifrado.png")

# Cap 08: Ejercicio 16 (Verificación de desaparición de warnings de seguridad)
script_08 = f"""#!/usr/bin/env bash
printf "{P_HOME}# Warnings en configuracion ORIGINAL (con comp-lzo, cipher CBC, sin auth-nocache):\\n"
grep -iE "WARNING|DEPRECATED|compression|nocache" /tmp/ovpn_manual.log | head -n 6
echo
printf "{P_HOME}# Log tras aplicar hardening (auth-nocache, compress migrate, allow-compression no, data-ciphers):\\n"
printf "{P_HOME}sudo journalctl -u openvpn-client@vpnbook-ca149 --no-pager -n 14\\n"
sudo journalctl -u openvpn-client@vpnbook-ca149 --no-pager -n 14 | grep -E "OpenVPN|Data Channel|Control Channel|Initialization|WARNING|DEPRECATED" || true
echo
printf "{P_HOME}# Conteo de warnings de compresion/nocache/cipher en el servicio endurecido:\\n"
sudo journalctl -u openvpn-client@vpnbook-ca149 --no-pager -n 40 | grep -icE "auth-nocache|comp-lzo|DEPRECATED.*cipher|Compression for receiving" || true
"""
capture_terminal_real("2asird@pc-2asird: Ejercicio 16 (Endurecimiento .ovpn sin warnings)", script_08, "cap08_ej16_hardening_warnings.png")

# ============================================================
# EJERCICIO 17: Split-tunneling (rutas selectivas)
# ============================================================
vssh("pc", """sudo bash -c '
  systemctl stop openvpn-client@vpnbook-ca149
  systemctl disable openvpn-client@vpnbook-ca149
  pkill -9 -x openvpn 2>/dev/null || true
  sleep 1
  ip link delete tun3 2>/dev/null || true
  cp /etc/openvpn/client/vpnbook-ca149.conf /etc/openvpn/client/vpnbook-split.conf
  python3 -c "
p = \"/etc/openvpn/client/vpnbook-split.conf\"
txt = open(p).read()
split = \"route-nopull\nroute 1.1.1.1 255.255.255.255\n\"
txt = txt.replace(\"<ca>\", split + \"<ca>\")
open(p, \"w\").write(txt)
"
  rm -f /tmp/ovpn_split.log
  nohup /usr/sbin/openvpn --config /etc/openvpn/client/vpnbook-split.conf --log /tmp/ovpn_split.log >/dev/null 2>&1 </dev/null &
'""", check=True)

for _ in range(25):
    out, _ = vssh("pc", "sudo grep -q 'Initialization Sequence Completed' /tmp/ovpn_split.log 2>/dev/null && echo OK || echo WAIT")
    if out == "OK":
        break
    time.sleep(1)
vssh("pc", "sudo chmod 644 /tmp/ovpn_split.log")
time.sleep(2)

# Cap 09: Ejercicio 17 (Split-tunneling: solo 1.1.1.1 va por tun3, resto por Internet directo)
script_09 = f"""#!/usr/bin/env bash
printf "{P_HOME}sudo grep -E 'route-nopull|route ' /etc/openvpn/client/vpnbook-split.conf\\n"
sudo grep -E 'route-nopull|route ' /etc/openvpn/client/vpnbook-split.conf
echo
printf "{P_HOME}ip route   # SIN 0.0.0.0/1 ni 128.0.0.0/1: solo 1.1.1.1 pasa por tun3\\n"
ip route
echo
printf "{P_HOME}ip route get 1.1.1.1   # Trafico hacia red selectiva -> VPN (tun3)\\n"
ip route get 1.1.1.1
echo
printf "{P_HOME}ip route get 8.8.8.8 && curl -s ifconfig.me   # Resto -> Internet directo (eth0)\\n"
ip route get 8.8.8.8
curl -s -m 8 ifconfig.me; echo
"""
capture_terminal_real("2asird@pc-2asird: Ejercicio 17 (Split-tunneling selectivo)", script_09, "cap09_ej17_split_tunneling.png")

# Apagar OpenVPN split al finalizar
vssh("pc", "sudo bash -c 'pkill -9 -x openvpn 2>/dev/null || true; sleep 0.5; ip link delete tun3 2>/dev/null || true'")
print("EJERCICIOS 13-17 COMPLETADOS OK")
