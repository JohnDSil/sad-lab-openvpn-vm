# Laboratorio de Redes: Configuración y Análisis de OpenVPN

**Ciclo:** 2.º ASIR · **Módulo:** Seguridad y Alta Disponibilidad (SAD)

## Documento principal
- 📄 **[Memoria técnica detallada en PDF (`Laboratorio_OpenVPN_2asird_VM.pdf`)](./Laboratorio_OpenVPN_2asird_VM.pdf)** (16 capturas reales de `xfce4-terminal` y Mozilla Firefox ESR en VMs Debian 12, 2 diagramas SVG, anatomía `.ovpn`, resolución de problemas, preguntas teóricas P8–P12, ejercicios prácticos 13–17 e investigación avanzada 18–20).

## Resumen de evidencias realizadas en VirtualBox
- **Práctica Guiada (Capturas 01–05):** Instalación de OpenVPN `2.6.14`, análisis de los 4 perfiles de VPNBook CA149, conexión real a `144.217.253.149:80` (Beauharnois, Quebec, Canadá), interfaz `tun3`, rutas `0.0.0.0/1` + `128.0.0.0/1` + excepción `/32`, verificación de IP en terminal y **Mozilla Firefox ESR**, `ping` y `dig`.
- **Resolución de problemas (Captura 05b):** Diagnóstico de procesos, interfaces, DNS y resolución real del error `Bad LZO decompression header byte: 42`.
- **Ejercicios Prácticos 13–17 (Capturas 06–09b):** Servicio `systemd` al arranque (`openvpn-client@vpnbook-ca149`), archivo externo de credenciales (`chmod 600`), análisis de cifrado con `tcpdump` (`tun3` en claro vs `eth0` cifrado `AES-256-GCM`), endurecimiento sin warnings (`auth-nocache`, `compress migrate`, `allow-compression no`, `data-ciphers`) y **split-tunneling** verificado por rutas y latencia (`1.1.1.1` ~125 ms por Canadá vs `8.8.8.8` ~11 ms directo por España).
- **Investigación Avanzada 18–20 (Capturas 10a–11):** Despliegue real de un servidor OpenVPN propio con Easy-RSA PKI y `tls-crypt` (`10.8.0.0/24`), comparativa detallada **OpenVPN vs WireGuard** y auditoría real de `/var/log/openvpn/openvpn.log` y `/var/log/openvpn/openvpn-status.log`.

## Contenido del repositorio
- `Laboratorio_OpenVPN_2asird_VM.pdf` — Memoria técnica entregable completa.
- `capturas/` — 16 capturas de pantalla reales tomadas dentro de las VMs Debian 12.
- `diagramas/` — 2 diagramas vectoriales SVG (`diag_ovpn_full.svg` y `diag_ovpn_split.svg`).
- Scripts de automatización y generación del PDF (`run_ovpn_*.py`, `gen_ovpn_diagrams.py`, `build_ovpn_pdf.py`).
