#!/usr/bin/env python3
import os
import subprocess

BASE = "/home/2asird/.gemini/antigravity/scratch/lab-openvpn-vm"
CAPS = os.path.join(BASE, "capturas")
DIAGS = os.path.join(BASE, "diagramas")
HTML_OUT = os.path.join(BASE, "Laboratorio_OpenVPN_2asird_VM.html")
PDF_OUT = os.path.join(BASE, "Laboratorio_OpenVPN_2asird_VM.pdf")


def read_svg(name):
    with open(os.path.join(DIAGS, name), "r", encoding="utf-8") as f:
        return f.read()


def img(name, caption):
    path = os.path.join(CAPS, name)
    return f"""
    <figure class="fig">
      <img src="file://{path}" alt="{caption}">
      <figcaption>{caption}</figcaption>
    </figure>
    """


html_doc = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>Laboratorio de Redes — Configuración y Análisis Detallado de OpenVPN</title>
<style>
  @page {{
    size: A4;
    margin: 14mm 14mm 15mm 14mm;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    font-family: 'DejaVu Sans', Arial, sans-serif;
    font-size: 9.4pt;
    line-height: 1.46;
    color: #1e293b;
    margin: 0;
    padding: 0;
  }}
  .cover {{
    page-break-after: always;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    padding: 7mm 6mm;
    border: 2px solid #1e3a8a;
    border-radius: 10px;
    background: linear-gradient(180deg, #eff6ff 0%, #ffffff 32%);
  }}
  .cover-top {{
    border-bottom: 3px solid #1d4ed8;
    padding-bottom: 8px;
  }}
  .badge-mod {{
    display: inline-block;
    background: #1d4ed8;
    color: #fff;
    font-size: 8.2pt;
    font-weight: 700;
    padding: 3px 10px;
    border-radius: 4px;
    letter-spacing: 0.4px;
    margin-bottom: 6px;
  }}
  .cover h1 {{
    font-size: 19.5pt;
    color: #0f172a;
    margin: 4px 0 4px 0;
    line-height: 1.18;
  }}
  .cover .subtitle {{
    font-size: 10pt;
    color: #334155;
    margin-bottom: 8px;
  }}
  .meta-table {{
    width: 100%;
    border-collapse: collapse;
    margin: 8px 0;
    font-size: 8.5pt;
  }}
  .meta-table th, .meta-table td {{
    border: 1px solid #cbd5e1;
    padding: 4.5px 7px;
    text-align: left;
  }}
  .meta-table th {{
    background: #f1f5f9;
    width: 26%;
    color: #0f172a;
  }}
  h2 {{
    font-size: 13.2pt;
    color: #1e3a8a;
    border-bottom: 2px solid #1d4ed8;
    padding-bottom: 3px;
    margin-top: 16px;
    margin-bottom: 8px;
    page-break-after: avoid;
  }}
  h3 {{
    font-size: 10.6pt;
    color: #0f172a;
    margin-top: 11px;
    margin-bottom: 5px;
    page-break-after: avoid;
  }}
  h4 {{
    font-size: 9.8pt;
    color: #1e40af;
    margin-top: 8px;
    margin-bottom: 4px;
    page-break-after: avoid;
  }}
  p {{ margin: 4px 0 7px 0; text-align: justify; }}
  ul, ol {{ margin: 4px 0 7px 18px; padding: 0; }}
  li {{ margin-bottom: 3px; }}
  code {{
    font-family: 'DejaVu Sans Mono', monospace;
    font-size: 8.3pt;
    background: #f1f5f9;
    padding: 1px 4px;
    border-radius: 3px;
    color: #0f172a;
  }}
  pre {{
    font-family: 'DejaVu Sans Mono', monospace;
    font-size: 8pt;
    background: #0f172a;
    color: #e2e8f0;
    padding: 8px 10px;
    border-radius: 6px;
    overflow-x: auto;
    margin: 6px 0 8px 0;
    page-break-inside: avoid;
  }}
  .fig {{
    margin: 8px 0 10px 0;
    text-align: center;
    page-break-inside: avoid;
  }}
  .fig img {{
    max-width: 100%;
    height: auto;
    border: 1px solid #94a3b8;
    border-radius: 5px;
    box-shadow: 0 2px 6px rgba(15,23,42,0.14);
  }}
  .fig figcaption {{
    font-size: 8.2pt;
    color: #475569;
    margin-top: 4px;
    font-style: italic;
  }}
  .diagram-box {{
    margin: 8px 0 10px 0;
    text-align: center;
    page-break-inside: avoid;
  }}
  .diagram-box svg {{
    max-width: 100%;
    height: auto;
  }}
  .qa-box {{
    background: #f8fafc;
    border-left: 4px solid #2563eb;
    padding: 7px 11px;
    margin: 7px 0 10px 0;
    border-radius: 0 6px 6px 0;
    page-break-inside: avoid;
  }}
  .qa-box strong {{ color: #1e3a8a; }}
  .callout {{
    background: #fefce8;
    border: 1px solid #fde047;
    border-left: 4px solid #ca8a04;
    padding: 8px 11px;
    border-radius: 6px;
    margin: 8px 0;
    page-break-inside: avoid;
  }}
  .callout-ok {{
    background: #f0fdf4;
    border: 1px solid #86efac;
    border-left: 4px solid #16a34a;
    padding: 8px 11px;
    border-radius: 6px;
    margin: 8px 0;
    page-break-inside: avoid;
  }}
  table.std {{
    width: 100%;
    border-collapse: collapse;
    margin: 6px 0 10px 0;
    font-size: 8.2pt;
    page-break-inside: avoid;
  }}
  table.std th, table.std td {{
    border: 1px solid #cbd5e1;
    padding: 4.5px 6.5px;
    text-align: left;
    vertical-align: top;
  }}
  table.std th {{
    background: #1e3a8a;
    color: #ffffff;
  }}
  table.std tr:nth-child(even) td {{
    background: #f8fafc;
  }}
  .pb {{ page-break-before: always; }}
</style>
</head>
<body>

<!-- ==================== PORTADA ==================== -->
<div class="cover">
  <div>
    <div class="cover-top">
      <div class="badge-mod">2.º ASIR · MÓDULO: SEGURIDAD Y ALTA DISPONIBILIDAD (SAD)</div>
      <h1>Laboratorio de Redes: Configuración y Análisis Detallado de OpenVPN</h1>
      <div class="subtitle">Memoria técnica exhaustiva con 16 capturas reales en máquinas virtuales Debian 12 (VirtualBox), 2 diagramas de arquitectura, resolución de problemas, ejercicios prácticos (13–17) e investigación avanzada (18–20)</div>
    </div>

    <table class="meta-table">
      <tr><th>Alumno / Usuario</th><td><code>2asird</code></td></tr>
      <tr><th>Fecha de realización</th><td>15 de diciembre de 2026</td></tr>
      <tr><th>Entorno virtualizado</th><td>2 máquinas virtuales reales en <b>VirtualBox</b> (Debian 12 Bookworm, OpenVPN <code>2.6.14</code>): VM cliente <code>t1-pc-2asird</code> (<code>10.100.0.10</code>, con escritorio X11/Openbox, <code>xfce4-terminal</code> y <b>Mozilla Firefox ESR</b>) y VM servidor <code>t1-instancia-a</code> (<code>10.100.0.50</code>, con Easy-RSA PKI y servidor OpenVPN propio).</td></tr>
      <tr><th>Perfiles VPNBook</th><td><code>vpnbook-openvpn-ca149.zip</code> (<code>tcp80</code>, <code>tcp443</code>, <code>udp53</code>, <code>udp25000</code>) → Servidor real en Beauharnois, Quebec, Canadá (<code>144.217.253.149</code>).</td></tr>
    </table>

    <h3 style="margin-top:6px;">Índice detallado de contenidos y evidencias</h3>
    <table class="std">
      <tr><th>Bloque</th><th>Contenidos documentados</th><th>Evidencias</th></tr>
      <tr>
        <td><b>1. Introducción y Anatomía <code>.ovpn</code></b></td>
        <td>Concepto de VPN, arquitectura OpenVPN, análisis línea a línea de todas las directivas y comparativa de los 4 perfiles de VPNBook CA149.</td>
        <td>Capturas 01 y 01b</td>
      </tr>
      <tr>
        <td><b>2. Práctica Guiada (Apartados 3–4)</b></td>
        <td>Instalación, conexión manual interactiva, disección del log TLS 1.3 / AES-256-GCM, interfaz <code>tun3</code>, tabla de rutas (<code>0.0.0.0/1</code> + <code>128.0.0.0/1</code>), cambio real de IP (terminal + Firefox ESR) y pruebas de <code>ping</code> y <code>dig</code>.</td>
        <td>Diagrama 1 + Capturas 02, 03, 04, 04b y 05</td>
      </tr>
      <tr>
        <td><b>3. Resolución de Problemas (Sección 5)</b></td>
        <td>Diagnóstico de procesos, interfaces, DNS y sockets; resolución del fallo real <code>Bad LZO decompression header byte: 42</code> y tabla de warnings de seguridad.</td>
        <td>Captura 05b</td>
      </tr>
      <tr>
        <td><b>4. Preguntas Teóricas (6.1 · P8–P12)</b></td>
        <td>TUN vs TAP, truco de rutas <code>/1</code>, ruta <code>/32</code> anti-bucle, TCP vs UDP (<i>TCP-over-TCP meltdown</i>) y ataque VORACLE sobre <code>comp-lzo</code>.</td>
        <td>Respuestas razonadas</td>
      </tr>
      <tr>
        <td><b>5. Ejercicios Prácticos (6.2 · Ej. 13–17)</b></td>
        <td>Servicio <code>systemd</code> al arranque, credenciales externas (<code>chmod 600</code>), análisis de cifrado con <code>tcpdump</code> (<code>tun3</code> vs <code>eth0</code>), endurecimiento sin warnings y <b>split-tunneling</b> verificado por rutas y latencia.</td>
        <td>Diagrama 2 + Capturas 06, 07, 08, 09 y 09b</td>
      </tr>
      <tr>
        <td><b>6. Investigación Avanzada (6.3 · Ej. 18–20)</b></td>
        <td>Despliegue completo de servidor OpenVPN con PKI Easy-RSA y <code>tls-crypt</code> (<code>10.8.0.0/24</code>), comparativa OpenVPN vs WireGuard y auditoría real de <code>openvpn.log</code> y <code>openvpn-status.log</code>.</td>
        <td>Capturas 10a, 10b y 11</td>
      </tr>
      <tr>
        <td><b>Anexo A</b></td>
        <td>Comandos de referencia rápida (gestión de OpenVPN y verificación de red).</td>
        <td>Tablas A.1 y A.2</td>
      </tr>
    </table>
  </div>
</div>

<!-- ==================== BLOQUE 1: ANATOMÍA .OVPN ==================== -->
<h2>1. Introducción, Instalación y Anatomía de los Archivos <code>.ovpn</code></h2>

<h3>1.1 Instalación de OpenVPN y verificación de versión</h3>
<p>En la máquina virtual cliente <code>t1-pc-2asird</code> (Debian 12 Bookworm) se actualizan los repositorios (<code>sudo apt update</code>) y se instala OpenVPN (<code>sudo apt install openvpn -y</code>). La verificación con <code>sudo openvpn --version</code> confirma la versión <code>OpenVPN 2.6.14</code> compilada con <code>OpenSSL 3.0.22</code>, soporte <code>AEAD</code> (cifrado autenticado como AES-256-GCM), <code>DCO</code> (<i>Data Channel Offload</i>) y <code>LZO/LZ4</code>.</p>
<p>El paquete descargado <code>vpnbook-openvpn-ca149.zip</code> se descomprime en <code>~/Descargas/vpnbook-openvpn-ca149</code>, obteniendo cuatro perfiles equivalentes que únicamente varían en el protocolo y puerto de transporte (<code>tcp80</code>, <code>tcp443</code>, <code>udp53</code> y <code>udp25000</code>).</p>
{img("cap01_instalacion_ovpn.png", "Captura 01 — Verificación de OpenVPN 2.6.14 en la VM Debian, contenido de ~/Descargas/vpnbook-openvpn-ca149 y primeras 18 líneas de vpnbook-ca149-tcp80.ovpn.")}

<h3>1.2 Comparativa de los 4 perfiles y anatomía línea a línea</h3>
<p>Mediante <code>grep</code> sobre los cuatro archivos <code>.ovpn</code> comprobamos que todos apuntan al servidor canadiense <code>144.217.253.149</code>, usan dispositivo de capa 3 <code>tun3</code>, solicitan usuario/contraseña (<code>auth-user-pass</code>) e incrustan en formato XML los bloques <code>&lt;ca&gt;</code> (certificado de la CA de VPNBook), <code>&lt;cert&gt;</code> (certificado cliente) y <code>&lt;key&gt;</code> (clave privada cliente). Se elige <code>vpnbook-ca149-tcp80.ovpn</code> porque el puerto TCP 80 rara vez es bloqueado por cortafuegos de aula o redes corporativas.</p>
{img("cap01b_anatomia_ovpn_completo.png", "Captura 01b — Comparativa de directivas entre los 4 perfiles (tcp80, tcp443, udp53, udp25000) y localización de los bloques XML de certificados (<ca>, <cert>, <key>).")}

<table class="std">
  <tr><th>Directiva en <code>vpnbook-ca149-tcp80.ovpn</code></th><th>Categoría</th><th>Función técnica y evaluación de seguridad</th></tr>
  <tr><td><code>client</code> / <code>pull</code></td><td>Básica</td><td>Activa modo cliente TLS y permite aceptar opciones empujadas por el servidor (<code>PUSH_REPLY</code>: rutas, IP virtual, DNS).</td></tr>
  <tr><td><code>dev tun3</code></td><td>Básica</td><td>Crea una interfaz virtual de <b>capa 3 (TUN)</b> con nombre explícito <code>tun3</code> para enrutamiento IP punto a punto.</td></tr>
  <tr><td><code>proto tcp</code> / <code>remote 144.217.253.149 80</code></td><td>Básica</td><td>Conecta mediante TCP al puerto 80 del servidor VPNBook en Quebec (evita bloqueos de UDP 53/1194).</td></tr>
  <tr><td><code>resolv-retry infinite</code> / <code>nobind</code></td><td>Básica</td><td>Reintenta indefinidamente la resolución DNS si falla y evita fijar un puerto local efímero específico.</td></tr>
  <tr><td><code>persist-key</code> / <code>persist-tun</code></td><td>Persistencia</td><td>Conserva las claves en memoria y mantiene levantada <code>tun3</code> durante reconexiones automáticas sin requerir privilegios root de nuevo.</td></tr>
  <tr><td><code>auth-user-pass</code></td><td>Seguridad</td><td>Solicita credenciales interactivas (o desde fichero). Conviene acompañarla siempre de <code>auth-nocache</code>.</td></tr>
  <tr><td><code>cipher AES-256-CBC</code></td><td>Seguridad (Deprecada)</td><td>Opción heredada; OpenVPN 2.6+ negocia <code>AES-256-GCM</code> automáticamente mediante <code>data-ciphers</code>.</td></tr>
  <tr><td><code>comp-lzo</code></td><td>Seguridad (Riesgo)</td><td><b>Vulnerable a VORACLE</b> y causa conflictos con servidores modernos sin compresión. Debe sustituirse por <code>compress migrate</code> + <code>allow-compression no</code>.</td></tr>
  <tr><td><code>redirect-gateway</code> / <code>route-delay 2</code></td><td>Enrutamiento</td><td>Redirige todo el tráfico por el túnel tras 2 s de espera. (Se elimina del cliente si el servidor ya envía <code>redirect-gateway def1</code>).</td></tr>
  <tr><td><code>verb 3</code></td><td>Diagnóstico</td><td>Nivel de detalle estándar en logs: muestra negociación TLS, asignación IP, rutas y estado final sin saturar la salida.</td></tr>
</table>

<!-- ==================== BLOQUE 2: PRÁCTICA GUIADA ==================== -->
<h2 class="pb">2. Práctica Guiada: Conexión, Rutas, IP Pública y Conectividad</h2>

<h3>2.1 Arquitectura del túnel Full-Tunnel</h3>
<div class="diagram-box">{read_svg("diag_ovpn_full.svg")}</div>

<h3>2.2 Conexión manual a VPNBook CA149 y disección del log</h3>
<p>Al ejecutar <code>sudo openvpn --config vpnbook-ca149-tcp80.ovpn</code> e introducir las credenciales (<code>vpnbook</code> / contraseña actual), analizamos las fases clave registradas en el log:</p>
<ol>
  <li><b>Transporte TCP:</b> <code>TCP connection established with [AF_INET]144.217.253.149:80</code>.</li>
  <li><b>Autenticación y Canal de Control:</b> se verifica la cadena X.509 (<code>CN=vpnbook.com</code> → <code>CN=server.vpnbook.com</code>) y se negocia <code>TLSv1.3</code> con <code>TLS_AES_256_GCM_SHA384</code> e intercambio de clave efímera <code>X25519</code> (Perfect Forward Secrecy).</li>
  <li><b>Interfaz virtual y Canal de Datos:</b> se abre <code>TUN/TAP device tun3</code> con IP local <code>10.102.65.x</code> y peer <code>10.102.65.y</code>, y se activa el cifrado AEAD <code>Data Channel: cipher 'AES-256-GCM'</code>.</li>
  <li><b>Inyección de rutas y confirmación:</b> se añaden <code>144.217.253.149/32</code> (vía <code>10.0.2.2</code>), <code>0.0.0.0/1</code> y <code>128.0.0.0/1</code> (vía el peer de <code>tun3</code>), culminando con <b><code>Initialization Sequence Completed</code></b>.</li>
</ol>
{img("cap02_conexion_log.png", "Captura 02 — Log real en tiempo real de la conexión manual a VPNBook CA149 mostrando TLSv1.3, tun3, AES-256-GCM, rutas y Initialization Sequence Completed.")}

<h3 class="pb">2.3 Verificación de la interfaz <code>tun3</code> y tabla de rutas (<code>ip a</code> / <code>ip route</code>)</h3>
<p>Sin cerrar la terminal de OpenVPN (ya que <code>Ctrl+C</code> destruiría el túnel), abrimos una segunda terminal y ejecutamos <code>ip a show tun3</code> e <code>ip route</code>. Observamos que <code>tun3</code> tiene las banderas <code>&lt;POINTOPOINT,MULTICAST,NOARP,UP,LOWER_UP&gt;</code> y MTU <code>1500</code>, confirmando un enlace punto a punto de capa 3 sin resolución ARP.</p>
{img("cap03_tun3_rutas.png", "Captura 03 — Verificación de la interfaz virtual tun3 y de la tabla de enrutamiento completa (ip route) con el túnel activo.")}

<table class="std">
  <tr><th>Entrada en <code>ip route</code></th><th>Significado técnico</th></tr>
  <tr><td><code>0.0.0.0/1 via 10.102.65.x dev tun3</code></td><td>Envía la mitad inferior del espacio IPv4 (<code>0.0.0.0 – 127.255.255.255</code>) por el túnel VPN.</td></tr>
  <tr><td><code>128.0.0.0/1 via 10.102.65.x dev tun3</code></td><td>Envía la mitad superior del espacio IPv4 (<code>128.0.0.0 – 255.255.255.255</code>) por el túnel VPN.</td></tr>
  <tr><td><code>144.217.253.149 via 10.0.2.2 dev eth0</code></td><td><b>Excepción crítica (/32):</b> el tráfico dirigido al propio servidor VPN sale por la interfaz física local para evitar un bucle infinito.</td></tr>
  <tr><td><code>default via 10.0.2.2 dev eth0</code></td><td>Ruta por defecto original preservada intacta (con menor prioridad <code>/0</code> que las rutas <code>/1</code>); al caer la VPN recupera el control automáticamente.</td></tr>
  <tr><td><code>10.0.2.0/24 dev eth0</code> y <code>10.100.0.0/24 dev eth1</code></td><td>Redes locales directamente conectadas (<code>/24</code>), que siguen siendo accesibles sin pasar por la VPN.</td></tr>
</table>

<h3>2.4 Verificación de IP pública y geolocalización (Terminal y Firefox ESR)</h3>
<p>Contrastamos la IP pública y geolocalización mediante <code>curl ifconfig.me</code> y <code>curl ipinfo.io</code> antes y después de establecer el túnel, y lo corroboramos visualmente abriendo <code>http://ipinfo.io/json</code> en <b>Mozilla Firefox ESR</b> dentro de la propia máquina virtual:</p>
<ul>
  <li><b>Sin VPN (ISP local):</b> IP <code>80.31.44.195</code> — Coria del Río, Andalucía, España (<code>AS3352 TELEFONICA DE ESPANA S.A.U.</code>).</li>
  <li><b>Con VPNBook CA149 (<code>tun3</code>):</b> IP <code>144.217.253.149</code> — Beauharnois, Quebec, Canadá (<code>AS16276 OVH SAS</code>).</li>
</ul>
{img("cap04_ip_publica_geo.png", "Captura 04 — Comparativa real en terminal de IP pública y geolocalización antes (España) y después (Canadá) de conectar a VPNBook.")}
{img("cap04b_firefox_ip_canada.png", "Captura 04b — Mozilla Firefox ESR en la VM Debian mostrando http://ipinfo.io/json con la IP canadiense real 144.217.253.149.")}

<h3 class="pb">2.5 Pruebas de conectividad y resolución DNS a través del túnel</h3>
<p>Comprobamos la conectividad extremo a extremo a través del túnel con tres pruebas: <code>ping -c 3</code> hacia el gateway VPN interno, <code>ping -c 3 8.8.8.8</code> hacia los servidores de Google (observando la latencia transatlántica real de ~120–230 ms propia del salto España → Canadá → Google) y una consulta DNS directa con <code>dig @8.8.8.8 google.com</code> devolviendo los registros <code>A</code> sin pérdida de paquetes.</p>
{img("cap05_conectividad_dns.png", "Captura 05 — Pruebas de conectividad por tun3: ping al gateway del túnel, ping a 8.8.8.8 (0 % pérdida) y consulta DNS con dig.")}

<!-- ==================== BLOQUE 3: RESOLUCIÓN DE PROBLEMAS ==================== -->
<h2>3. Resolución de Problemas Comunes y Diagnóstico (Sección 5)</h2>

<p>Durante la ejecución real en OpenVPN 2.6.14 se verificaron los procedimientos de diagnóstico de red y procesos descritos en el apartado 5 del guion:</p>
{img("cap05b_diagnostico_seccion5.png", "Captura 05b — Comandos de diagnóstico de la Sección 5: proceso activo de OpenVPN (ps aux), estado de interfaces (ip -br link), configuración DNS (/etc/resolv.conf) y socket TCP establecido hacia 144.217.253.149:80.")}

<div class="callout">
  <strong>Incidencia real diagnosticada y resuelta durante el laboratorio:</strong><br>
  1. <b>Error de descompresión LZO (<code>Bad LZO decompression header byte: 42</code>):</b> Al conectar con el perfil original <code>vpnbook-ca149-tcp80.ovpn</code>, el archivo contenía la directiva obsoleta <code>comp-lzo</code> mientras que el servidor remoto deshabilitó la compresión. Como resultado, el túnel levantaba <code>tun3</code> pero descartaba los paquetes de retorno. <b>Solución:</b> eliminar <code>comp-lzo</code> y añadir <code>compress migrate</code> + <code>allow-compression no</code>.<br>
  2. <b>Interfaz ocupada (<code>Cannot ioctl TUNSETIFF tun3: Device or resource busy</code>):</b> Si queda un proceso OpenVPN previo colgado, la segunda instancia no puede reutilizar <code>tun3</code>. <b>Solución:</b> terminar procesos previos (<code>sudo pkill -9 -x openvpn</code>) y liberar la interfaz (<code>sudo ip link delete tun3 2&gt;/dev/null</code>) antes de reconectar.
</div>

<table class="std">
  <tr><th>Síntoma / Warning</th><th>Causa probable</th><th>Solución aplicada y verificada</th></tr>
  <tr><td>Atascado en <code>UDPv4 link remote</code></td><td>Firewall bloqueando UDP 53 o interferencia de otra VPN.</td><td>Cambiar a perfil <code>tcp80</code> o <code>tcp443</code>; revisar procesos con <code>ps aux | grep openvpn</code>.</td></tr>
  <tr><td>No aparece <code>tun3</code> en <code>ip a</code></td><td>Se pulsó <code>Ctrl+C</code>, conexión incompleta o doble instancia.</td><td>Matar instancias colgadas, limpiar <code>tun3</code> y esperar a <code>Initialization Sequence Completed</code>.</td></tr>
  <tr><td><code>Compression for receiving enabled</code></td><td>Directiva <code>comp-lzo</code> habilitada (riesgo VORACLE).</td><td>Eliminar <code>comp-lzo</code>; añadir <code>compress migrate</code> y <code>allow-compression no</code>.</td></tr>
  <tr><td><code>Passwords may cache in memory</code></td><td>Falta <code>auth-nocache</code> junto a <code>auth-user-pass</code>.</td><td>Añadir <code>auth-nocache</code> al archivo <code>.ovpn</code> / <code>.conf</code>.</td></tr>
  <tr><td><code>No server certificate verification</code></td><td>Falta <code>remote-cert-tls server</code> (habitual en VPNs gratuitas).</td><td>En producción (y en nuestro servidor propio del Ej. 18), exigir siempre <code>remote-cert-tls server</code>.</td></tr>
</table>

<!-- ==================== BLOQUE 4: PREGUNTAS TEÓRICAS ==================== -->
<h2 class="pb">4. Ejercicios de Evaluación — 6.1 Preguntas Teóricas (P8–P12)</h2>

<div class="qa-box">
  <p><strong>Pregunta 8 — ¿Cuál es la diferencia principal entre una interfaz TUN y una interfaz TAP?</strong><br>
  • <b>TUN (Capa 3 — Red / IP):</b> Trabaja exclusivamente con paquetes IP en un enlace punto a punto (<code>POINTOPOINT, NOARP</code>). No transporta cabeceras Ethernet, direcciones MAC ni tráfico broadcast/multicast (como ARP o NetBIOS). Es más eficiente, consume menos ancho de banda y es la opción estándar para VPNs de acceso remoto a Internet o enrutamiento entre subredes.<br>
  • <b>TAP (Capa 2 — Enlace / Ethernet):</b> Emula una tarjeta de red Ethernet virtual completa y encapsula tramas Ethernet íntegras. Permite realizar <i>bridging</i> (extender una misma VLAN/subred L2 a través de la VPN) y transportar protocolos no-IP o tráfico broadcast/DHCP, pero introduce mayor sobrecarga de cabeceras y tráfico innecesario.</p>

  <p><strong>Pregunta 9 — ¿Por qué OpenVPN crea dos rutas (<code>0.0.0.0/1</code> y <code>128.0.0.0/1</code>) en lugar de modificar directamente la ruta <code>default</code>?</strong><br>
  Por la regla de <b>coincidencia de prefijo más largo (<i>Longest Prefix Match</i>)</b> del núcleo IP. La unión de <code>0.0.0.0/1</code> (primer bit = 0, rango <code>0.0.0.0–127.255.255.255</code>) y <code>128.0.0.0/1</code> (primer bit = 1, rango <code>128.0.0.0–255.255.255.255</code>) abarca exactamente todo el espacio IPv4, igual que <code>0.0.0.0/0</code> (<code>default</code>), pero al tener máscara <code>/1</code> siempre ganan en prioridad frente a <code>/0</code>. La gran ventaja operativa es que <b>no se borra ni modifica la ruta <code>default</code> original</b>: si OpenVPN termina inesperadamente o pierde la conexión, basta con retirar las dos rutas <code>/1</code> para restaurar instantáneamente la salida original sin depender de renovar el DHCP.</p>

  <p><strong>Pregunta 10 — Explica por qué la IP del servidor VPN (<code>144.217.253.149</code>) tiene una ruta específica hacia la red local en lugar de ir por el túnel.</strong><br>
  Los paquetes cifrados que encapsulan el tráfico VPN deben viajar físicamente desde <code>eth0</code> hacia el servidor remoto <code>144.217.253.149:80</code>. Como <code>144.217.253.149</code> pertenece al bloque <code>128.0.0.0/1</code>, si no existiera la ruta de host <code>144.217.253.149/32 via 10.0.2.2 dev eth0</code> (más específica: <code>/32 &gt; /1</code>), el kernel redirigiría los propios paquetes del túnel de vuelta hacia <code>tun3</code>, generando un <b>bucle infinito de encapsulación</b> que inutilizaría inmediatamente la conexión.</p>

  <p><strong>Pregunta 11 — ¿Qué ventajas tiene TCP sobre UDP para VPN? ¿Y qué desventajas?</strong><br>
  • <b>Ventajas de TCP:</b> (1) Gran capacidad para atravesar cortafuegos restrictivos, redes Wi-Fi de hoteles/institutos y proxies HTTP que bloquean UDP pero permiten TCP 80/443. (2) Entrega fiable y ordenada nativa en la capa de transporte.<br>
  • <b>Desventajas de TCP:</b> (1) <b><i>TCP-over-TCP meltdown</i></b>: al transportar conexiones TCP dentro de un túnel TCP, una pérdida de paquete dispara temporizadores de retransmisión y control de congestión en ambas capas de forma desincronizada, provocando colapsos severos de rendimiento y picos de latencia. (2) Mayor sobrecarga de cabecera (20 bytes frente a 8 bytes de UDP) y mayor latencia en el establecimiento.</p>

  <p><strong>Pregunta 12 — ¿Por qué la compresión LZO es considerada un riesgo de seguridad?</strong><br>
  Porque aplicar compresión antes de cifrar hace que la longitud del texto cifrado dependa de la entropía y redundancia del texto plano. Esto habilita el ataque de canal lateral <b>VORACLE</b> (variante de CRIME/BREACH sobre VPN): un atacante que observe el tamaño de los paquetes cifrados del túnel y consiga que el navegador de la víctima envíe peticiones con texto controlado junto a un secreto (por ejemplo, una cookie HTTP de sesión) puede deducir el secreto carácter a carácter observando cuándo disminuye el tamaño comprimido. La contramedida definitiva es deshabilitar la compresión (<code>compress migrate</code> + <code>allow-compression no</code>).</p>
</div>

<!-- ==================== BLOQUE 5: EJERCICIOS PRÁCTICOS ==================== -->
<h2 class="pb">5. Ejercicios de Evaluación — 6.2 Ejercicios Prácticos (Ej. 13 a 17)</h2>

<h3>5.1 Ejercicios 13 y 14 — Archivo externo de credenciales y servicio <code>systemd</code> al arranque</h3>
<p>Para automatizar la conexión sin intervención manual y que arranque automáticamente con el sistema operativo:</p>
<ol>
  <li>Se crea el fichero de credenciales <code>/etc/openvpn/client/vpnbook-auth.txt</code> (línea 1: usuario <code>vpnbook</code>, línea 2: contraseña) restringiendo sus permisos estrictamente a <code>600</code> (<code>-rw------- root root</code>) para evitar que usuarios sin privilegios lean la contraseña.</li>
  <li>Se copia y adapta la configuración en <code>/etc/openvpn/client/vpnbook-ca149.conf</code> apuntando a <code>auth-user-pass /etc/openvpn/client/vpnbook-auth.txt</code> e incorporando las directivas de endurecimiento.</li>
  <li>Se habilita e inicia la unidad instanciada de <code>systemd</code>: <code>sudo systemctl enable --now openvpn-client@vpnbook-ca149</code>.</li>
</ol>
{img("cap06_ej13_14_systemd_auth.png", "Captura 06 (Ej. 13 y 14) — Permisos 600 en /etc/openvpn/client/, directivas de seguridad aplicadas y servicio systemd enabled + active (running).")}

<h3>5.2 Ejercicio 15 — Captura de tráfico con <code>tcpdump</code> y análisis del cifrado</h3>
<p>Para comprobar empíricamente dónde se produce el cifrado, capturamos paquetes simultáneamente en la interfaz virtual <code>tun3</code> y en la interfaz física <code>eth0</code> mientras ejecutamos <code>ping 8.8.8.8</code>:</p>
<ul>
  <li><b>En <code>tun3</code> (<code>sudo tcpdump -i tun3 -n -c 6 icmp</code>):</b> el tráfico aún no ha pasado por OpenVPN (o ya ha sido descifrado al volver), por lo que se observan claramente los mensajes <code>ICMP echo request</code> y <code>ICMP echo reply</code> entre <code>10.102.65.158</code> y <code>8.8.8.8</code>.</li>
  <li><b>En <code>eth0</code> (<code>sudo tcpdump -i eth0 host 144.217.253.149 -n -c 4 -X</code>):</b> solo se observa tráfico TCP hacia <code>144.217.253.149:80</code> cuyo volcado hexadecimal/ASCII es completamente aleatorio e ilegible, demostrando que el payload viaja cifrado con <b>AES-256-GCM</b> y ningún observador en la red local puede ver ni el contenido ni el destino real (<code>8.8.8.8</code>).</li>
</ul>
{img("cap07_ej15_tcpdump_cifrado.png", "Captura 07 (Ej. 15) — Contraste con tcpdump: ICMP en claro dentro de tun3 frente a tráfico totalmente cifrado en eth0 hacia 144.217.253.149:80.")}

<h3 class="pb">5.3 Ejercicio 16 — Implementación de recomendaciones de seguridad y eliminación de warnings</h3>
<p>Partiendo de los avisos detectados en el log original (<code>DEPRECATED OPTION: --cipher set to 'AES-256-CBC'</code>, <code>--allow-compression is not set to 'no'</code>, <code>this configuration may cache passwords in memory</code> y <code>redirect-gateway</code> duplicado), aplicamos el siguiente bloque endurecido en <code>/etc/openvpn/client/vpnbook-ca149.conf</code>:</p>
<pre>auth-user-pass /etc/openvpn/client/vpnbook-auth.txt
auth-nocache
compress migrate
allow-compression no
data-ciphers AES-256-GCM:AES-128-GCM</pre>
<p>Al auditar <code>journalctl -u openvpn-client@vpnbook-ca149</code> se confirma que el conteo de avisos de caché de contraseñas, compresión LZO y cifrado deprecado se reduce a <b><code>0</code></b>, negociando limpiamente <code>TLSv1.3</code> y <code>AES-256-GCM</code>.</p>
{img("cap08_ej16_hardening_warnings.png", "Captura 08 (Ej. 16) — Comparativa de warnings en el log original frente al servicio endurecido (conteo de warnings de compresión, nocache y cipher deprecado = 0).")}

<h3>5.4 Ejercicio 17 — Configuración de rutas selectivas (<i>Split-Tunneling</i>)</h3>
<p>En entornos corporativos suele ser deseable que únicamente el tráfico hacia una red o servidor concreto atraviese la VPN, mientras que la navegación general a Internet salga directamente por la conexión local para no saturar el túnel ni añadir latencia.</p>
<div class="diagram-box">{read_svg("diag_ovpn_split.svg")}</div>
<p>Para lograrlo creamos <code>/etc/openvpn/client/vpnbook-split.conf</code> añadiendo las directivas <code>route-nopull</code> (ignora las rutas <code>0.0.0.0/1</code> y <code>128.0.0.0/1</code> enviadas por VPNBook) y <code>route 1.1.1.1 255.255.255.255</code> (enruta exclusivamente <code>1.1.1.1</code> por <code>tun3</code>). Lo verificamos de dos formas independientes:</p>
<ol>
  <li><b>Tabla y decisión de rutas (Captura 09):</b> <code>ip route</code> carece de rutas <code>/1</code>; <code>ip route get 1.1.1.1</code> devuelve <code>dev tun3</code>, mientras que <code>ip route get 8.8.8.8</code> devuelve <code>dev eth0</code> y <code>curl ifconfig.me</code> muestra la IP directa del ISP español (<code>80.31.44.195</code>).</li>
  <li><b>Verificación por latencia real (Captura 09b):</b> <code>ping 1.1.1.1</code> presenta latencia transatlántica (~120 ms, pasando por Quebec vía <code>tun3</code>), mientras que <code>ping 8.8.8.8</code> responde en ~20 ms directamente desde España por <code>eth0</code>.</li>
</ol>
{img("cap09_ej17_split_tunneling.png", "Captura 09 (Ej. 17) — Tabla de rutas en split-tunneling, ip route get 1.1.1.1 (tun3) vs 8.8.8.8 (eth0) y salida directa por 80.31.44.195.")}
{img("cap09b_split_tunnel_latencia.png", "Captura 09b (Ej. 17) — Confirmación por latencia real: 1.1.1.1 vía Canadá (tun3) frente a 8.8.8.8 directo vía España (eth0).")}

<!-- ==================== BLOQUE 6: INVESTIGACIÓN AVANZADA ==================== -->
<h2 class="pb">6. Ejercicios de Evaluación — 6.3 Investigación Avanzada (Ej. 18 a 20)</h2>

<h3>6.1 Ejercicio 18 — Configuración completa de un servidor OpenVPN propio</h3>
<p>Se ha desplegado, documentado y probado un servidor OpenVPN completo en la máquina virtual <code>t1-instancia-a</code> (<code>10.100.0.50</code>, procedimiento idéntico en Ubuntu 22.04 y Debian 12) con infraestructura de clave pública (PKI) propia:</p>
<pre># 1. Instalación y despliegue de Easy-RSA (PKI)
sudo apt update && sudo apt install -y openvpn easy-rsa
sudo cp -r /usr/share/easy-rsa/* /etc/openvpn/easy-rsa/
cd /etc/openvpn/easy-rsa
./easyrsa init-pki
EASYRSA_REQ_CN="ASIR-OpenVPN-CA" ./easyrsa build-ca nopass
./easyrsa gen-dh
./easyrsa build-server-full vpn-server nopass
./easyrsa build-client-full cliente-2asird nopass
sudo openvpn --genkey secret /etc/openvpn/server/ta.key   # clave tls-crypt anti-DoS

# 2. Habilitar IP forwarding y arrancar el servicio systemd
sudo sysctl -w net.ipv4.ip_forward=1
sudo systemctl enable --now openvpn-server@server</pre>
{img("cap10a_ej18_pki_serverconf.png", "Captura 10a (Ej. 18) — Certificados X.509 generados con Easy-RSA, contenido íntegro de /etc/openvpn/server/server.conf y net.ipv4.ip_forward = 1.")}
{img("cap10_ej18_servidor_openvpn.png", "Captura 10b (Ej. 18) — Servicio openvpn-server@server activo en t1-instancia-a (tun0: 10.8.0.1) y conexión exitosa desde pc-2asird (tun0: 10.8.0.6) con ping 0 % pérdida.")}

<h3 class="pb">6.2 Ejercicio 19 — Comparativa técnica detallada: OpenVPN vs WireGuard</h3>
<table class="std">
  <tr><th>Dimensión</th><th>OpenVPN (2.6+)</th><th>WireGuard</th></tr>
  <tr><td><b>Arquitectura y base de código</b></td><td>Históricamente en espacio de usuario (<i>userspace</i>) con OpenSSL; DCO acelera el plano de datos en kernel en 2.6+. Más de 100.000 líneas de código.</td><td>Integrado nativamente en el núcleo Linux (desde 5.6). Solo ~4.000 líneas de código, lo que reduce drásticamente la superficie de ataque y facilita auditorías formales.</td></tr>
  <tr><td><b>Rendimiento y eficiencia</b></td><td>Bueno, pero mayor consumo de CPU/batería por cambios de contexto y negociación TLS.</td><td>Sobresaliente: multi-hilo en kernel, menor latencia, mayor ancho de banda y reconexión silenciosa casi instantánea en cambios de Wi-Fi a 4G/5G.</td></tr>
  <tr><td><b>Criptografía y seguridad</b></td><td>Muy flexible (TLS 1.3, X.509/PKI, RSA/ECDSA, AES-256-GCM, ChaCha20). Exige configurar bien el endurecimiento para desactivar opciones heredadas (CBC, LZO).</td><td>Criptografía moderna fija y opinada (Noise Protocol Framework, Curve25519, ChaCha20-Poly1305, BLAKE2s, SipHash). Inmune a ataques de degradación (<i>downgrade</i>).</td></tr>
  <tr><td><b>Transporte y cortafuegos</b></td><td><b>UDP y TCP:</b> puede operar en TCP 443 para atravesar cortafuegos estrictos y proxies corporativos.</td><td><b>Solo UDP:</b> puede ser bloqueado en redes muy restrictivas que solo permiten TCP 80/443.</td></tr>
  <tr><td><b>Facilidad de configuración</b></td><td>Más compleja (PKI/Easy-RSA, certificados, CRLs), pero ofrece funciones empresariales maduras (usuario+contraseña, LDAP/RADIUS, asignación dinámica DHCP/pool).</td><td>Extremadamente simple (claves pública/privada estilo SSH y ficheros de ~10 líneas), pero la asignación dinámica de IPs y gestión centralizada de usuarios requiere herramientas externas.</td></tr>
</table>

<h3>6.3 Ejercicio 20 — Análisis real de logs y estadísticas del servidor OpenVPN</h3>
<p>Con acceso directo al servidor OpenVPN en <code>t1-instancia-a</code>, se provocó primero un intento de conexión no autorizado sin la clave <code>tls-crypt</code> y posteriormente una conexión legítima con el certificado firmado <code>cliente-2asird</code>, analizando los dos ficheros de auditoría del servidor:</p>
<ul>
  <li><b>Detección de intentos fallidos en <code>/var/log/openvpn/openvpn.log</code>:</b> el servidor rechaza inmediatamente los paquetes malformados o no autenticados procedentes de <code>10.100.0.10:60911</code> registrando <code>TLS Error: tls-crypt unwrapping failed</code> (protección efectiva frente a escaneos de puertos y ataques DoS sobre la pila TLS).</li>
  <li><b>Auditoría de conexiones válidas:</b> el log registra la verificación X.509 (<code>VERIFY OK: depth=0, CN=cliente-2asird</code>), la asignación de IP virtual del pool (<code>MULTI_sva: pool returned IPv4=10.8.0.6</code>) y el cifrado negociado (<code>Data Channel: cipher 'AES-256-GCM'</code>).</li>
  <li><b>Estadísticas de uso en <code>/var/log/openvpn/openvpn-status.log</code>:</b> la sección <code>CLIENT_LIST</code> informa en formato CSV del cliente conectado (<code>cliente-2asird</code>), IP y puerto real (<code>10.100.0.10:41361</code>), IP virtual (<code>10.8.0.6</code>), volumen exacto de tráfico (<code>3574 bytes</code> recibidos / <code>3471 bytes</code> enviados), hora de inicio y algoritmo activo, junto con la tabla de enrutamiento interna (<code>ROUTING_TABLE</code>).</li>
</ul>
{img("cap11_ej20_logs_servidor.png", "Captura 11 (Ej. 20) — Auditoría real de /var/log/openvpn/openvpn.log (error tls-crypt + conexión válida) y estadísticas de tráfico en openvpn-status.log.")}

<!-- ==================== ANEXO A ==================== -->
<h2>Anexo A — Comandos de Referencia Rápida</h2>
<table class="std">
  <tr><th>Categoría</th><th>Comando</th><th>Descripción</th></tr>
  <tr><td><b>A.1 Gestión</b></td><td><code>sudo openvpn --config archivo.ovpn</code></td><td>Conectar manualmente en modo interactivo viendo el log en tiempo real.</td></tr>
  <tr><td><b>A.1 Gestión</b></td><td><code>sudo pkill -x openvpn</code> / <code>sudo killall openvpn</code></td><td>Detener todas las instancias manuales de OpenVPN activas.</td></tr>
  <tr><td><b>A.1 Gestión</b></td><td><code>ps aux | grep openvpn</code></td><td>Comprobar si existen procesos OpenVPN en ejecución.</td></tr>
  <tr><td><b>A.1 Gestión</b></td><td><code>sudo systemctl enable --now openvpn-client@nombre</code></td><td>Habilitar al arranque e iniciar el cliente VPN como servicio <code>systemd</code>.</td></tr>
  <tr><td><b>A.1 Gestión</b></td><td><code>sudo systemctl enable --now openvpn-server@server</code></td><td>Habilitar al arranque e iniciar el servidor OpenVPN propio.</td></tr>
  <tr><td><b>A.2 Red</b></td><td><code>ip a show tun3</code> / <code>ip route</code></td><td>Inspeccionar la interfaz virtual TUN y la tabla de rutas (<code>0.0.0.0/1</code>, <code>128.0.0.0/1</code>).</td></tr>
  <tr><td><b>A.2 Red</b></td><td><code>ip route get 1.1.1.1</code></td><td>Verificar exactamente por qué interfaz y gateway sale un destino concreto.</td></tr>
  <tr><td><b>A.2 Red</b></td><td><code>curl ifconfig.me</code> / <code>curl ipinfo.io</code></td><td>Comprobar la IP pública de salida y su geolocalización actual.</td></tr>
  <tr><td><b>A.2 Red</b></td><td><code>ping -c 3 8.8.8.8</code> / <code>dig @8.8.8.8 google.com</code></td><td>Probar conectividad IP y resolución DNS a través del túnel.</td></tr>
  <tr><td><b>A.2 Red</b></td><td><code>sudo tcpdump -i tun3 -n</code></td><td>Capturar tráfico en la interfaz del túnel para análisis de red y cifrado.</td></tr>
</table>

</body>
</html>
"""

with open(HTML_OUT, "w", encoding="utf-8") as f:
    f.write(html_doc)

subprocess.run(
    [
        "/usr/bin/google-chrome",
        "--headless=new",
        "--no-sandbox",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={PDF_OUT}",
        f"file://{HTML_OUT}",
    ],
    check=True,
    stdout=subprocess.DEVNULL,
    stderr=subprocess.DEVNULL,
)

print("PDF EXHAUSTIVO OPENVPN GENERADO:", PDF_OUT, "tamaño:", os.path.getsize(PDF_OUT), "bytes")
