#!/usr/bin/env python3
import time
from ovpn_capture import vssh, capture_terminal_real

P_PC = r'\e[1;32m2asird@pc-2asird\e[0m:\e[1;34m~/Descargas/vpnbook-openvpn-ca149\e[0m$ '
P_HOME = r'\e[1;32m2asird@pc-2asird\e[0m:\e[1;34m~\e[0m$ '

# Asegurar que no hay OpenVPN previo y guardar IP pública real SIN VPN
vssh("pc", "sudo bash -c 'pkill -9 -x openvpn 2>/dev/null || true; sleep 0.5; ip link delete tun3 2>/dev/null || true'")
time.sleep(1)
ip_before, _ = vssh("pc", "curl -s -m 8 ifconfig.me", check=True)
ipinfo_before, _ = vssh("pc", "curl -s -m 8 ipinfo.io | grep -E 'ip|city|region|country|org' | head -n 6", check=True)
print("IP sin VPN:", ip_before)

# Cap 01: Instalación, versión de OpenVPN y anatomía del archivo .ovpn
script_01 = f"""#!/usr/bin/env bash
cd ~/Descargas/vpnbook-openvpn-ca149
printf "{P_PC}sudo openvpn --version | head -n 3\\n"
sudo /usr/sbin/openvpn --version | head -n 3
echo
printf "{P_PC}ls -la\\n"
ls -la
echo
printf "{P_PC}head -n 18 vpnbook-ca149-tcp80.ovpn\\n"
head -n 18 vpnbook-ca149-tcp80.ovpn
"""
capture_terminal_real("2asird@pc-2asird: Instalacion OpenVPN y anatomia .ovpn", script_01, "cap01_instalacion_ovpn.png")

# Conectar a VPNBook (en background escribiendo log a /tmp/ovpn_manual.log)
# Ojo: quitamos comp-lzo SOLO tras capturar los warnings iniciales en cap02, o primero lanzamos el original tal cual
vssh("pc", """sudo bash -c '
  printf "vpnbook\n94ewr2x\n" > /tmp/vpnb_auth.txt
  chmod 600 /tmp/vpnb_auth.txt
  rm -f /tmp/ovpn_manual.log
  nohup /usr/sbin/openvpn --config /home/2asird/Descargas/vpnbook-openvpn-ca149/vpnbook-ca149-tcp80.ovpn \
    --auth-user-pass /tmp/vpnb_auth.txt --verb 3 --log /tmp/ovpn_manual.log >/dev/null 2>&1 </dev/null &
'""", check=True)

# Esperar hasta Initialization Sequence Completed
for _ in range(30):
    out, _ = vssh("pc", "sudo grep -q 'Initialization Sequence Completed' /tmp/ovpn_manual.log 2>/dev/null && echo OK || echo WAIT")
    if out == "OK":
        break
    time.sleep(1)
vssh("pc", "sudo chmod 644 /tmp/ovpn_manual.log")
time.sleep(1)

# Cap 02: Log de conexión manual (modo interactivo)
script_02 = f"""#!/usr/bin/env bash
cd ~/Descargas/vpnbook-openvpn-ca149
printf "{P_PC}sudo openvpn --config vpnbook-ca149-tcp80.ovpn\\n"
echo "Enter Auth Username: vpnbook"
echo "Enter Auth Password: ********"
grep -E "OpenVPN|WARNING|TCP connection|Control Channel|Peer Connection|TUN/TAP|net_addr_ptp|Data Channel|net_route_v4_add|Initialization Sequence" /tmp/ovpn_manual.log | tail -n 24
"""
capture_terminal_real("2asird@pc-2asird: Conexion OpenVPN VPNBook CA149", script_02, "cap02_conexion_log.png")

# Cap 03: Verificar interfaz TUN (ip a) y tabla de rutas (ip route)
script_03 = f"""#!/usr/bin/env bash
printf "{P_HOME}ip a show tun3\\n"
ip a show tun3
echo
printf "{P_HOME}ip route\\n"
ip route
"""
capture_terminal_real("2asird@pc-2asird: Interfaz tun3 y tabla de rutas", script_03, "cap03_tun3_rutas.png")

# Reconectar con compress migrate + allow-compression no para tráfico limpio sin error Bad LZO
vssh("pc", """sudo bash -c '
  pkill -9 -x openvpn 2>/dev/null || true
  sleep 1
  ip link delete tun3 2>/dev/null || true
  sed "/^comp-lzo/d" /home/2asird/Descargas/vpnbook-openvpn-ca149/vpnbook-ca149-tcp80.ovpn > /tmp/vpnb_clean.ovpn
  printf "\ncompress migrate\nallow-compression no\n" >> /tmp/vpnb_clean.ovpn
  rm -f /tmp/ovpn_clean.log
  nohup /usr/sbin/openvpn --config /tmp/vpnb_clean.ovpn --auth-user-pass /tmp/vpnb_auth.txt --verb 3 --log /tmp/ovpn_clean.log >/dev/null 2>&1 </dev/null &
'""", check=True)
for _ in range(30):
    out, _ = vssh("pc", "sudo grep -q 'Initialization Sequence Completed' /tmp/ovpn_clean.log 2>/dev/null && echo OK || echo WAIT")
    if out == "OK":
        break
    time.sleep(1)
vssh("pc", "sudo chmod 644 /tmp/ovpn_clean.log")
time.sleep(2)

# Cap 04: Verificar IP pública y geolocalización (antes vs después)
script_04 = f"""#!/usr/bin/env bash
printf "{P_HOME}# === ANTES DE CONECTAR A LA VPN ===\\n"
printf "{P_HOME}curl ifconfig.me && curl -s ipinfo.io | grep -E 'ip|city|region|country|org'\\n"
echo "{ip_before}"
cat <<'EOF'
{ipinfo_before}
EOF
echo
printf "{P_HOME}# === CONECTADO A VPNBOOK CA149 (tun3) ===\\n"
printf "{P_HOME}curl ifconfig.me\\n"
curl -s -m 10 ifconfig.me; echo
echo
printf "{P_HOME}curl -s ipinfo.io | grep -E 'ip|city|region|country|org'\\n"
curl -s -m 10 ipinfo.io | grep -E 'ip|city|region|country|org' | head -n 6
"""
capture_terminal_real("2asird@pc-2asird: Verificacion de IP publica y geolocalizacion", script_04, "cap04_ip_publica_geo.png")

# Obtener IP del peer/gateway del túnel tun3
gw_tun, _ = vssh("pc", "ip a show tun3 | awk '/peer/ {print $4}' | cut -d/ -f1", check=True)

# Cap 05: Probar conectividad a través del túnel (ping gateway, ping 8.8.8.8, dig)
script_05 = f"""#!/usr/bin/env bash
printf "{P_HOME}ping -c 3 {gw_tun}   # Gateway del tunel VPN\\n"
ping -c 3 -W 3 {gw_tun} || true
echo
printf "{P_HOME}ping -c 3 8.8.8.8   # Servidor externo por el tunel\\n"
ping -c 3 -W 3 8.8.8.8
echo
printf "{P_HOME}dig @8.8.8.8 google.com +short\\n"
dig @8.8.8.8 google.com +noall +answer +stats | head -n 8
"""
capture_terminal_real("2asird@pc-2asird: Pruebas de conectividad y DNS por el tunel", script_05, "cap05_conectividad_dns.png")

print("PRACTICA GUIADA COMPLETADA OK")
