#!/usr/bin/env python3
import os

OUT = "/home/2asird/.gemini/antigravity/scratch/lab-openvpn-vm/diagramas"
os.makedirs(OUT, exist_ok=True)

DEFS = """
  <defs>
    <marker id="ab" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#1d4ed8"/>
    </marker>
    <marker id="ag" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#15803d"/>
    </marker>
    <marker id="ao" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#c2410c"/>
    </marker>
  </defs>
  <style>
    .bg { fill: #f8fafc; stroke: #cbd5e1; stroke-width: 1.5; rx: 10; }
    .b-pc { fill: #eff6ff; stroke: #2563eb; stroke-width: 2; rx: 8; }
    .b-vpn { fill: #f0fdf4; stroke: #16a34a; stroke-width: 2; rx: 8; }
    .b-net { fill: #fefce8; stroke: #ca8a04; stroke-width: 2; rx: 8; }
    .t { font-family: 'DejaVu Sans', sans-serif; font-size: 13px; font-weight: 700; fill: #0f172a; }
    .s { font-family: 'DejaVu Sans Mono', monospace; font-size: 10.5px; fill: #334155; }
    .lbl { font-family: 'DejaVu Sans', sans-serif; font-size: 10.5px; font-weight: 700; }
    .tun { stroke: #15803d; stroke-width: 4; stroke-dasharray: 8,4; fill: none; }
    .dir { stroke: #c2410c; stroke-width: 2.5; fill: none; }
    .loc { stroke: #1d4ed8; stroke-width: 2.5; fill: none; }
  </style>
"""

svg_full = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 860 250" width="860" height="250">
{DEFS}
  <rect x="4" y="4" width="852" height="242" class="bg"/>
  <text x="18" y="28" class="t">Arquitectura Full-Tunnel OpenVPN (redirect-gateway def1: 0.0.0.0/1 + 128.0.0.0/1)</text>

  <rect x="20" y="48" width="265" height="178" class="b-pc"/>
  <text x="32" y="70" class="t">VM Cliente (t1-pc-2asird)</text>
  <text x="32" y="88" class="s">eth0: 10.0.2.15 (ISP ES: 80.31.44.195)</text>
  <rect x="32" y="100" width="240" height="44" fill="#dbeafe" stroke="#1d4ed8" rx="5"/>
  <text x="40" y="118" class="s">tun3 (Capa 3): 10.102.65.x</text>
  <text x="40" y="135" class="s" fill="#1d4ed8">Rutas: 0.0.0.0/1 y 128.0.0.0/1</text>
  <rect x="32" y="154" width="240" height="58" fill="#e0f2fe" stroke="#0284c7" rx="5"/>
  <text x="40" y="172" class="s">OpenVPN 2.6.14 (TLS 1.3)</text>
  <text x="40" y="188" class="s">Cifra con AES-256-GCM</text>
  <text x="40" y="204" class="s" fill="#9a3412">Excepcion /32 -> 10.0.2.2 (eth0)</text>

  <line x1="285" y1="142" x2="438" y2="142" class="tun" marker-end="url(#ag)"/>
  <rect x="296" y="106" width="132" height="24" fill="#dcfce7" stroke="#16a34a" rx="4"/>
  <text x="303" y="122" class="lbl" fill="#166534">Túnel AES-256-GCM</text>
  <text x="308" y="162" class="s">TCP puerto 80</text>
  <text x="304" y="178" class="s">hacia 144.217.253.149</text>

  <rect x="446" y="48" width="218" height="178" class="b-vpn"/>
  <text x="458" y="70" class="t">Servidor VPNBook CA149</text>
  <text x="458" y="88" class="s">IP: 144.217.253.149:80</text>
  <text x="458" y="104" class="s">Beauharnois, Quebec (CA)</text>
  <rect x="458" y="118" width="194" height="54" fill="#bbf7d0" stroke="#16a34a" rx="5"/>
  <text x="466" y="138" class="s">Descifra paquete IP</text>
  <text x="466" y="156" class="s">NAT salida -> 144.217.253.149</text>
  <text x="458" y="204" class="s">Peer VPN: 10.102.65.x</text>

  <line x1="664" y1="142" x2="722" y2="142" class="dir" marker-end="url(#ao)"/>
  <rect x="730" y="74" width="112" height="128" class="b-net"/>
  <text x="752" y="102" class="t">Internet</text>
  <text x="740" y="126" class="s">ifconfig.me</text>
  <text x="740" y="144" class="s">ipinfo.io</text>
  <text x="740" y="162" class="s">8.8.8.8</text>
  <text x="740" y="184" class="lbl" fill="#854d0e">Ve IP Canadá</text>
</svg>"""

svg_split = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 860 240" width="860" height="240">
{DEFS}
  <rect x="4" y="4" width="852" height="232" class="bg"/>
  <text x="18" y="28" class="t">Ejercicio 17 — Split-Tunneling selectivo (route-nopull + route 1.1.1.1 255.255.255.255)</text>

  <rect x="20" y="54" width="235" height="158" class="b-pc"/>
  <text x="32" y="78" class="t">VM Cliente (t1-pc-2asird)</text>
  <text x="32" y="98" class="s">route-nopull (sin /1)</text>
  <rect x="32" y="110" width="210" height="40" fill="#dcfce7" stroke="#16a34a" rx="5"/>
  <text x="40" y="134" class="s">1.1.1.1/32 -> dev tun3</text>
  <rect x="32" y="160" width="210" height="40" fill="#ffedd5" stroke="#ea580c" rx="5"/>
  <text x="40" y="184" class="s">default -> 10.0.2.2 (eth0)</text>

  <!-- Rama superior VPN -->
  <line x1="255" y1="126" x2="430" y2="96" class="tun" marker-end="url(#ag)"/>
  <text x="278" y="96" class="lbl" fill="#166534">Túnel cifrado (~120 ms)</text>
  <rect x="438" y="54" width="185" height="72" class="b-vpn"/>
  <text x="450" y="76" class="t">VPNBook CA149</text>
  <text x="450" y="96" class="s">144.217.253.149</text>
  <text x="450" y="114" class="s">Quebec, Canadá</text>
  <line x1="623" y1="90" x2="684" y2="90" class="loc" marker-end="url(#ab)"/>
  <rect x="692" y="54" width="148" height="72" class="b-net"/>
  <text x="706" y="78" class="t">Red selectiva</text>
  <text x="706" y="98" class="s">1.1.1.1 (Cloudflare)</text>
  <text x="706" y="116" class="lbl" fill="#166534">Sale por Canadá</text>

  <!-- Rama inferior directa -->
  <line x1="255" y1="176" x2="684" y2="176" class="dir" marker-end="url(#ao)"/>
  <text x="380" y="166" class="lbl" fill="#9a3412">Salida directa por ISP sin VPN (~20 ms)</text>
  <rect x="692" y="140" width="148" height="72" class="b-net"/>
  <text x="706" y="164" class="t">Resto Internet</text>
  <text x="706" y="184" class="s">8.8.8.8 / ifconfig</text>
  <text x="706" y="202" class="lbl" fill="#9a3412">IP ES 80.31.44.195</text>
</svg>"""

with open(os.path.join(OUT, "diag_ovpn_full.svg"), "w", encoding="utf-8") as f:
    f.write(svg_full)
with open(os.path.join(OUT, "diag_ovpn_split.svg"), "w", encoding="utf-8") as f:
    f.write(svg_split)
print("2 diagramas SVG de OpenVPN generados OK")
