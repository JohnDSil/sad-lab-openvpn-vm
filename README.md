# Laboratorio de Redes: Guía Completa de Configuración y Análisis de OpenVPN

> **Ciclo:** 2.º ASIR · **Módulo:** Seguridad y Alta Disponibilidad (SAD)  
> **Entorno:** Máquinas virtuales reales Debian 12 (VirtualBox) · OpenVPN `2.6.14` · Perfil `vpnbook-openvpn-ca149.zip`  
> 📄 **Versión en PDF detallada lista para entregar:** [`Laboratorio_OpenVPN_2asird_VM.pdf`](./Laboratorio_OpenVPN_2asird_VM.pdf)

---

## Tabla de contenidos

1. [Instalación y anatomía de los archivos `.ovpn`](#1-instalación-y-anatomía-de-los-archivos-ovpn)
2. [Práctica Guiada: Conexión, rutas, IP pública y conectividad](#2-práctica-guiada-conexión-rutas-ip-pública-y-conectividad)
3. [Resolución de problemas comunes y diagnóstico](#3-resolución-de-problemas-comunes-y-diagnóstico)
4. [Ejercicios de Evaluación — 6.1 Preguntas Teóricas (P8–P12)](#4-ejercicios-de-evaluación--61-preguntas-teóricas-p8p12)
5. [Ejercicios de Evaluación — 6.2 Ejercicios Prácticos (Ej. 13–17)](#5-ejercicios-de-evaluación--62-ejercicios-prácticos-ej-1317)
6. [Ejercicios de Evaluación — 6.3 Investigación Avanzada (Ej. 18–20)](#6-ejercicios-de-evaluación--63-investigación-avanzada-ej-1820)
7. [Anexo A — Comandos de referencia rápida](#7-anexo-a--comandos-de-referencia-rápida)

---

## 1. Instalación y anatomía de los archivos `.ovpn`

### 1.1 Instalación de OpenVPN y descompresión de perfiles

```bash
sudo apt update
sudo apt install openvpn -y
sudo openvpn --version
cd ~/Descargas/vpnbook-openvpn-ca149 && ls -la
```

![Captura 01 - Instalación OpenVPN y anatomía .ovpn](./capturas/cap01_instalacion_ovpn.png)

### 1.2 Comparativa de los 4 perfiles y directivas clave

Los cuatro archivos incluidos en `vpnbook-openvpn-ca149.zip` apuntan al servidor canadiense `144.217.253.149` diferenciándose solo en protocolo y puerto (`tcp80`, `tcp443`, `udp53` y `udp25000`). Se utiliza `vpnbook-ca149-tcp80.ovpn` porque el puerto TCP 80 rara vez está bloqueado por cortafuegos de aula o corporativos.

![Captura 01b - Comparativa de los 4 perfiles .ovpn](./capturas/cap01b_anatomia_ovpn_completo.png)

| Directiva | Categoría | Función y análisis de seguridad |
| :--- | :--- | :--- |
| `client` / `pull` | Básica | Modo cliente TLS; acepta opciones empujadas por el servidor (`PUSH_REPLY`: rutas, IP, DNS). |
| `dev tun3` | Básica | Crea interfaz virtual de **capa 3 (TUN)** punto a punto para enrutamiento IP. |
| `proto tcp` / `remote 144.217.253.149 80` | Básica | Transporte TCP por el puerto 80 hacia VPNBook Canadá. |
| `resolv-retry infinite` / `nobind` | Básica | Reintento infinito de resolución DNS y puerto local dinámico. |
| `persist-key` / `persist-tun` | Persistencia | Mantiene claves e interfaz `tun3` en reconexiones automáticas. |
| `auth-user-pass` | Seguridad | Solicita usuario/contraseña (recomendado acompañarla de `auth-nocache`). |
| `cipher AES-256-CBC` | Deprecada | OpenVPN 2.6+ negocia `AES-256-GCM` mediante `data-ciphers`. |
| `comp-lzo` | **Riesgo** | Vulnerable a **VORACLE** y provoca errores con servidores sin compresión. Sustituir por `compress migrate` + `allow-compression no`. |
| `verb 3` | Logs | Verbosidad estándar para diagnosticar el handshake TLS, IP y rutas. |

---

## 2. Práctica Guiada: Conexión, rutas, IP pública y conectividad

### 2.1 Arquitectura del túnel Full-Tunnel

![Diagrama Full-Tunnel OpenVPN](./diagramas/diag_ovpn_full.svg)

### 2.2 Conexión manual interactiva y análisis del log

```bash
cd ~/Descargas/vpnbook-openvpn-ca149
sudo openvpn --config vpnbook-ca149-tcp80.ovpn
```

En el log en tiempo real se verifican las 4 fases críticas:
1. **Conexión TCP:** `TCP connection established with [AF_INET]144.217.253.149:80`.
2. **Canal de Control:** `Control Channel: TLSv1.3, cipher TLS_AES_256_GCM_SHA384` con intercambio efímero `X25519`.
3. **Interfaz virtual y Canal de Datos:** `TUN/TAP device tun3 opened` y `Data Channel: cipher 'AES-256-GCM'`.
4. **Rutas y estado final:** inyección de `144.217.253.149/32`, `0.0.0.0/1` y `128.0.0.0/1` → **`Initialization Sequence Completed`**.

![Captura 02 - Log de conexión a VPNBook CA149](./capturas/cap02_conexion_log.png)

### 2.3 Verificación de interfaz `tun3` y tabla de rutas

Sin pulsar `Ctrl+C` en la terminal de OpenVPN, abrimos otra terminal y comprobamos `ip a show tun3` e `ip route`:

![Captura 03 - Interfaz tun3 y tabla de rutas](./capturas/cap03_tun3_rutas.png)

| Ruta en `ip route` | Significado |
| :--- | :--- |
| `0.0.0.0/1 via 10.102.65.x dev tun3` | Mitad inferior de IPv4 (`0.0.0.0–127.255.255.255`) por la VPN. |
| `128.0.0.0/1 via 10.102.65.x dev tun3` | Mitad superior de IPv4 (`128.0.0.0–255.255.255.255`) por la VPN. |
| `144.217.253.149 via 10.0.2.2 dev eth0` | **Excepción `/32`:** el servidor VPN sale por la red física para evitar un bucle infinito. |
| `default via 10.0.2.2 dev eth0` | Ruta original preservada intacta (menor prioridad `/0` que `/1`). |

### 2.4 Verificación de IP pública y geolocalización (Terminal y Firefox ESR)

- **Antes de la VPN (ISP España):** `80.31.44.195` — Coria del Río, Andalucía, ES (`AS3352 TELEFONICA DE ESPANA S.A.U.`).
- **Conectado a VPNBook CA149:** `144.217.253.149` — Beauharnois, Quebec, Canadá (`AS16276 OVH SAS`).

![Captura 04 - Comparativa IP pública y geolocalización](./capturas/cap04_ip_publica_geo.png)

![Captura 04b - Mozilla Firefox ESR mostrando ipinfo.io desde Canadá](./capturas/cap04b_firefox_ip_canada.png)

### 2.5 Pruebas de conectividad y DNS por el túnel

```bash
ping -c 3 <gateway_tun3>
ping -c 3 8.8.8.8
dig @8.8.8.8 google.com
```

![Captura 05 - Pruebas de conectividad y DNS](./capturas/cap05_conectividad_dns.png)

---

## 3. Resolución de problemas comunes y diagnóstico

![Captura 05b - Diagnóstico Sección 5](./capturas/cap05b_diagnostico_seccion5.png)

> [!WARNING]
> **Incidencia real resuelta durante la práctica:**
> - **`Bad LZO decompression header byte: 42`:** El perfil antiguo incluía `comp-lzo`, mientras que el servidor VPNBook moderno no comprime. Eliminando `comp-lzo` y añadiendo `compress migrate` + `allow-compression no` el tráfico fluyó inmediatamente.
> - **`Cannot ioctl TUNSETIFF tun3: Device or resource busy`:** Ocurre cuando queda una instancia anterior colgada. Se resuelve con `sudo pkill -9 -x openvpn && sudo ip link delete tun3 2>/dev/null`.

---

## 4. Ejercicios de Evaluación — 6.1 Preguntas Teóricas (P8–P12)

- **P8 (TUN vs TAP):** **TUN** opera en **capa 3 (IP)**, encapsulando solo paquetes IP punto a punto sin broadcast y con menor sobrecarga (ideal para VPNs de enrutamiento/Internet). **TAP** opera en **capa 2 (Ethernet)**, emulando una tarjeta Ethernet con direcciones MAC, ARP y broadcast (útil para *bridging* L2, pero con mayor sobrecarga).
- **P9 (¿Por qué `0.0.0.0/1` y `128.0.0.0/1` en vez de cambiar `default`?):** Por *Longest Prefix Match*, las dos rutas `/1` juntas cubren el 100 % de IPv4 y tienen mayor prioridad que `0.0.0.0/0` (`default`). Así OpenVPN redirige todo el tráfico **sin borrar la ruta `default` original**, garantizando una recuperación limpia si la VPN se desconecta.
- **P10 (¿Por qué `144.217.253.149` tiene ruta específica por la red local?):** Porque los paquetes cifrados del túnel deben salir físicamente por `eth0` hacia el servidor VPN. Sin esa ruta `/32`, coincidirían con `128.0.0.0/1` y volverían a entrar en `tun3`, provocando un **bucle infinito de encapsulación**.
- **P11 (Ventajas y desventajas de TCP frente a UDP en VPN):** **TCP** atraviesa firewalls/proxies restrictivos (puertos 80/443) y garantiza entrega ordenada, pero sufre ***TCP-over-TCP meltdown*** (retransmisiones dobles y colapso de congestión ante pérdidas) y mayor latencia/sobrecarga. **UDP** es más rápido y evita ese colapso.
- **P12 (¿Por qué `comp-lzo` es un riesgo de seguridad?):** Habilita el ataque de canal lateral **VORACLE** (análogo a CRIME/BREACH): la compresión antes del cifrado hace que la longitud del paquete cifrado filtre información sobre secretos (como cookies de sesión) si un atacante inyecta texto elegido.

---

## 5. Ejercicios de Evaluación — 6.2 Ejercicios Prácticos (Ej. 13–17)

### 5.1 Ejercicios 13 y 14 — Credenciales externas (`chmod 600`) y servicio `systemd` al arranque

```bash
sudo printf "vpnbook\n<CONTRASEÑA>\n" > /etc/openvpn/client/vpnbook-auth.txt
sudo chmod 600 /etc/openvpn/client/vpnbook-auth.txt
# En /etc/openvpn/client/vpnbook-ca149.conf:
# auth-user-pass /etc/openvpn/client/vpnbook-auth.txt
sudo systemctl enable --now openvpn-client@vpnbook-ca149
sudo systemctl status openvpn-client@vpnbook-ca149
```

![Captura 06 - Ejercicios 13 y 14 systemd y credenciales](./capturas/cap06_ej13_14_systemd_auth.png)

### 5.2 Ejercicio 15 — Captura con `tcpdump` y análisis del cifrado (`tun3` vs `eth0`)

Mientras hacemos `ping 8.8.8.8`:
- En **`tun3`** (`sudo tcpdump -i tun3 -n -c 6 icmp`) se observan los paquetes ICMP **en claro** antes de cifrarse.
- En **`eth0`** (`sudo tcpdump -i eth0 host 144.217.253.149 -n -c 4 -X`) todo el contenido hacia `144.217.253.149:80` aparece **completamente cifrado (`AES-256-GCM`)**.

![Captura 07 - Ejercicio 15 tcpdump tun3 vs eth0](./capturas/cap07_ej15_tcpdump_cifrado.png)

### 5.3 Ejercicio 16 — Endurecimiento de `.ovpn` y eliminación de warnings

Directivas aplicadas en `/etc/openvpn/client/vpnbook-ca149.conf` (eliminando `comp-lzo` y `cipher AES-256-CBC`):

```ini
auth-user-pass /etc/openvpn/client/vpnbook-auth.txt
auth-nocache
compress migrate
allow-compression no
data-ciphers AES-256-GCM:AES-128-GCM
```

El conteo de warnings de compresión, caché de contraseñas y cifrado deprecado en `journalctl` se reduce a **`0`**:

![Captura 08 - Ejercicio 16 endurecimiento sin warnings](./capturas/cap08_ej16_hardening_warnings.png)

### 5.4 Ejercicio 17 — Split-tunneling (rutas selectivas)

![Diagrama Split-Tunneling](./diagramas/diag_ovpn_split.svg)

Añadiendo `route-nopull` y `route 1.1.1.1 255.255.255.255` en `/etc/openvpn/client/vpnbook-split.conf`:
- `ip route get 1.1.1.1` → sale por **`tun3`** (latencia transatlántica **125,6 ms** vía Canadá).
- `ip route get 8.8.8.8` y `curl ifconfig.me` → salen directos por **`eth0`** (latencia **10,9 ms** e IP directa de España `80.31.44.195`).

![Captura 09 - Ejercicio 17 split-tunneling rutas](./capturas/cap09_ej17_split_tunneling.png)

![Captura 09b - Ejercicio 17 comparativa de latencia](./capturas/cap09b_split_tunnel_latencia.png)

---

## 6. Ejercicios de Evaluación — 6.3 Investigación Avanzada (Ej. 18–20)

### 6.1 Ejercicio 18 — Servidor OpenVPN completo propio con Easy-RSA PKI y `tls-crypt`

Desplegado en la VM `t1-instancia-a` (`10.100.0.50`, red VPN `10.8.0.0/24`):

```bash
sudo apt update && sudo apt install -y openvpn easy-rsa
sudo cp -r /usr/share/easy-rsa/* /etc/openvpn/easy-rsa/
cd /etc/openvpn/easy-rsa
./easyrsa init-pki
EASYRSA_REQ_CN="ASIR-OpenVPN-CA" ./easyrsa build-ca nopass
./easyrsa gen-dh
./easyrsa build-server-full vpn-server nopass
./easyrsa build-client-full cliente-2asird nopass
sudo openvpn --genkey secret /etc/openvpn/server/ta.key
sudo sysctl -w net.ipv4.ip_forward=1
sudo systemctl enable --now openvpn-server@server
```

![Captura 10a - PKI Easy-RSA y server.conf](./capturas/cap10a_ej18_pki_serverconf.png)

![Captura 10b - Servidor OpenVPN activo y túnel 10.8.0.0/24](./capturas/cap10_ej18_servidor_openvpn.png)

### 6.2 Ejercicio 19 — Comparativa OpenVPN vs WireGuard

| Criterio | OpenVPN (2.6+) | WireGuard |
| :--- | :--- | :--- |
| **Arquitectura y código** | Espacio de usuario (DCO opcional en 2.6+), >100.000 líneas con OpenSSL. | Integrado en el núcleo Linux (~4.000 líneas, muy fácil de auditar). |
| **Rendimiento y latencia** | Bueno, pero mayor consumo de CPU/batería. | Excelente: multi-hilo en kernel, mínima latencia y *roaming* instantáneo. |
| **Criptografía** | Flexible (TLS 1.3, X.509/PKI, AES-256-GCM); requiere endurecimiento. | Opinada y moderna fija (Noise, Curve25519, ChaCha20-Poly1305, BLAKE2s). |
| **Transporte / Firewalls** | **UDP y TCP** (puede camuflarse en TCP 443). | **Solo UDP** (más fácil de bloquear en redes estrictas). |
| **Configuración** | Más compleja (PKI/Easy-RSA), muy madura para LDAP/RADIUS. | Muy sencilla (claves tipo SSH y ficheros de ~10 líneas). |

### 6.3 Ejercicio 20 — Análisis real de logs y estadísticas del servidor

En `t1-instancia-a` auditamos `/var/log/openvpn/openvpn.log` (detectando un intento fallido `TLS Error: tls-crypt unwrapping failed` y la conexión válida `VERIFY OK: CN=cliente-2asird` → `10.8.0.6`) y `/var/log/openvpn/openvpn-status.log` (`CLIENT_LIST` con bytes recibidos/enviados y `ROUTING_TABLE`):

![Captura 11 - Análisis de logs y estadísticas del servidor](./capturas/cap11_ej20_logs_servidor.png)

---

## 7. Anexo A — Comandos de referencia rápida

| Categoría | Comando | Uso |
| :--- | :--- | :--- |
| **Gestión** | `sudo openvpn --config archivo.ovpn` | Conectar manualmente en modo interactivo. |
| **Gestión** | `sudo pkill -x openvpn` | Detener instancias manuales activas. |
| **Gestión** | `sudo systemctl enable --now openvpn-client@nombre` | Iniciar y habilitar cliente VPN como servicio `systemd`. |
| **Red** | `ip a show tun3` / `ip route` / `ip route get 1.1.1.1` | Inspeccionar interfaz TUN, tabla y decisión de rutas. |
| **Red** | `curl ifconfig.me` / `curl ipinfo.io` | Verificar IP pública y geolocalización. |
| **Red** | `sudo tcpdump -i tun3 -n` | Capturar y analizar tráfico del túnel. |
