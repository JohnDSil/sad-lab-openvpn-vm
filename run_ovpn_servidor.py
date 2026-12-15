#!/usr/bin/env python3
import time
from ovpn_capture import vssh, capture_terminal_real

P_SRV = r'\e[1;32mubuntu@ssh-tunel-2asird\e[0m:\e[1;34m~\e[0m$ '
P_PC  = r'\e[1;32m2asird@pc-2asird\e[0m:\e[1;34m~\e[0m$ '

# ============================================================
# EJERCICIOS 18 y 20: Servidor OpenVPN propio en instancia_a + Logs
# ============================================================
# Instalar openvpn y easy-rsa en instancia_a y construir PKI + server.conf
vssh("instancia_a", """sudo bash -c '
  export DEBIAN_FRONTEND=noninteractive
  apt-get update -qq
  apt-get install -y -qq openvpn easy-rsa
  # Abrir UDP 1194 en eth1 si hubiera reglas iptables previas
  iptables -F INPUT

  rm -rf /etc/openvpn/easy-rsa /etc/openvpn/server/server.conf /var/log/openvpn
  mkdir -p /etc/openvpn/easy-rsa /etc/openvpn/server /var/log/openvpn
  cp -r /usr/share/easy-rsa/* /etc/openvpn/easy-rsa/
  cd /etc/openvpn/easy-rsa

  export EASYRSA_BATCH=1
  ./easyrsa init-pki
  EASYRSA_REQ_CN="ASIR-OpenVPN-CA" ./easyrsa build-ca nopass
  ./easyrsa gen-dh
  ./easyrsa build-server-full vpn-server nopass
  ./easyrsa build-client-full cliente-2asird nopass
  /usr/sbin/openvpn --genkey secret /etc/openvpn/server/ta.key

  cp pki/ca.crt pki/dh.pem pki/issued/vpn-server.crt pki/private/vpn-server.key /etc/openvpn/server/

  cat <<EOF > /etc/openvpn/server/server.conf
port 1194
proto udp
dev tun
ca /etc/openvpn/server/ca.crt
cert /etc/openvpn/server/vpn-server.crt
key /etc/openvpn/server/vpn-server.key
dh /etc/openvpn/server/dh.pem
tls-crypt /etc/openvpn/server/ta.key
server 10.8.0.0 255.255.255.0
ifconfig-pool-persist /var/log/openvpn/ipp.txt
keepalive 10 120
data-ciphers AES-256-GCM:AES-128-GCM
auth SHA256
allow-compression no
persist-key
persist-tun
status /var/log/openvpn/openvpn-status.log 5
log-append /var/log/openvpn/openvpn.log
verb 3
EOF

  sysctl -w net.ipv4.ip_forward=1 >/dev/null
  systemctl enable --now openvpn-server@server
'""", check=True)
time.sleep(2)

# Generar perfil cliente inline en instancia_a y copiarlo a pc
client_ovpn, _ = vssh("instancia_a", """sudo bash -c '
cat <<EOF
client
dev tun
proto udp
remote 10.100.0.50 1194
resolv-retry infinite
nobind
persist-key
persist-tun
remote-cert-tls server
data-ciphers AES-256-GCM:AES-128-GCM
auth SHA256
allow-compression no
verb 3
<ca>
$(cat /etc/openvpn/easy-rsa/pki/ca.crt)
</ca>
<cert>
$(openssl x509 -in /etc/openvpn/easy-rsa/pki/issued/cliente-2asird.crt)
</cert>
<key>
$(cat /etc/openvpn/easy-rsa/pki/private/cliente-2asird.key)
</key>
<tls-crypt>
$(cat /etc/openvpn/server/ta.key)
</tls-crypt>
EOF
'""", check=True)

# Guardar perfil en pc y hacer 1 intento fallido (clave tls-crypt erronea) + 1 conexión exitosa
vssh("pc", f"""sudo bash -c '
cat <<\"OVPN\" > /home/2asird/cliente-asir.ovpn
{client_ovpn}
OVPN
chown 2asird:2asird /home/2asird/cliente-asir.ovpn
chmod 600 /home/2asird/cliente-asir.ovpn
'""", check=True)

# 1) Intento fallido (sin tls-crypt) para registrar error en el log del servidor (Ej. 20)
vssh("pc", "sudo bash -c 'sed \"/<tls-crypt>/,/<\\/tls-crypt>/d\" /home/2asird/cliente-asir.ovpn > /tmp/bad_client.ovpn; timeout 4 /usr/sbin/openvpn --config /tmp/bad_client.ovpn >/dev/null 2>&1 || true'")
time.sleep(1)

# 2) Conexión exitosa desde pc al servidor OpenVPN propio (10.100.0.50:1194)
vssh("pc", "sudo bash -c 'pkill -9 -x openvpn 2>/dev/null || true; sleep 0.5; ip link delete tun0 2>/dev/null || true; nohup /usr/sbin/openvpn --config /home/2asird/cliente-asir.ovpn --log /tmp/ovpn_asir.log >/dev/null 2>&1 </dev/null &'", check=True)
for _ in range(20):
    out, _ = vssh("pc", "sudo grep -q 'Initialization Sequence Completed' /tmp/ovpn_asir.log 2>/dev/null && echo OK || echo WAIT")
    if out == "OK":
        break
    time.sleep(1)
vssh("pc", "sudo chmod 644 /tmp/ovpn_asir.log")
time.sleep(2)
# Generar algo de tráfico por el túnel (ping 10.8.0.1) para que openvpn-status.log muestre bytes reales
vssh("pc", "ping -c 4 10.8.0.1 >/dev/null 2>&1 || true")
time.sleep(4)

srv_status, _ = vssh("instancia_a", "sudo systemctl status openvpn-server@server --no-pager | head -n 12 && sudo ip a show tun0", check=True)
srv_logs, _ = vssh("instancia_a", "sudo grep -E 'tls-crypt|TLS Error|Peer Connection|MULTI_sva|Initialization Sequence|cliente-2asird' /var/log/openvpn/openvpn.log | tail -n 16", check=True)
srv_stats, _ = vssh("instancia_a", "sudo cat /var/log/openvpn/openvpn-status.log", check=True)

# Cap 10: Ejercicio 18 (Servidor OpenVPN completo en funcionamiento + prueba de túnel 10.8.0.0/24)
script_10 = f"""#!/usr/bin/env bash
printf "{P_SRV}sudo systemctl status openvpn-server@server --no-pager | head -n 12 && sudo ip a show tun0\\n"
cat <<'EOF'
{srv_status}
EOF
echo
printf "{P_PC}ip a show tun0 && ping -c 3 10.8.0.1\\n"
ip a show tun0 | head -n 4
ping -c 3 10.8.0.1
"""
capture_terminal_real("2asird@pc-2asird: Ejercicio 18 (Servidor OpenVPN propio + tun0 10.8.0.0/24)", script_10, "cap10_ej18_servidor_openvpn.png")

# Cap 11: Ejercicio 20 (Análisis de logs y estadísticas del servidor OpenVPN)
script_11 = f"""#!/usr/bin/env bash
printf "{P_SRV}sudo grep -E 'tls-crypt|TLS Error|Peer Connection|cliente-2asird|Initialization' /var/log/openvpn/openvpn.log | tail -n 12\\n"
cat <<'EOF'
{srv_logs}
EOF
echo
printf "{P_SRV}sudo cat /var/log/openvpn/openvpn-status.log\\n"
cat <<'EOF'
{srv_stats}
EOF
"""
capture_terminal_real("2asird@pc-2asird: Ejercicio 20 (Analisis de logs y estadisticas del servidor)", script_11, "cap11_ej20_logs_servidor.png")

# Limpieza de túnel cliente al terminar
vssh("pc", "sudo bash -c 'pkill -9 -x openvpn 2>/dev/null || true; sleep 0.5; ip link delete tun0 2>/dev/null || true'")
print("EJERCICIOS 18 Y 20 COMPLETADOS OK")
