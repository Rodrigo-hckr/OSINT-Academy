"""
Motor de simulación OSINT.
- NUNCA ejecuta comandos reales del sistema operativo.
- NUNCA genera tráfico de red hacia hosts externos.
- Toda la salida es sintética y educativa.
"""
from schemas.schemas import LabCommandIn, LabResultOut
import random
import re


OBJECTIVE_MAP = {
    "dork":   "dork",
    "whois":  "whois",
    "dns":    "dns",
    "shodan": "shodan",
    "meta":   "meta",
    "nmap":   "nmap",
}

# Datos sintéticos para simulaciones
FAKE_IPS   = ["93.184.216.34", "172.217.14.110", "151.101.65.121"]
FAKE_ORGS  = ["Example Corp Inc.", "CloudFlare Inc.", "Fastly CDN"]
FAKE_PORTS = [80, 443, 22, 8080, 8443]


def _dork(args: list[str]) -> list[str]:
    query = " ".join(args) if args else 'site:ejemplo.com filetype:pdf "confidential"'
    operators = {
        "site:":     "limita la búsqueda a un dominio específico",
        "filetype:": "filtra por extensión de archivo",
        "inurl:":    "el término debe aparecer en la URL",
        "intitle:":  "el término debe aparecer en el título",
        '"':         "busca la frase exacta entre comillas",
        "OR":        "operador lógico alternativo",
        "-":         "excluye el término de los resultados",
    }
    lines = [
        f"[DORK BUILDER] query: {query}",
        "─── Análisis de operadores ─────────────────",
    ]
    for op, desc in operators.items():
        if op in query:
            lines.append(f"  ✓ {op:<12} {desc}")
    lines += [
        "─── Seguridad ──────────────────────────────",
        "  Usa solo en dominios para los que tienes autorización.",
        "  Referencia: OWASP Testing Guide - OTG-INFO-001",
    ]
    return lines


def _whois(args: list[str]) -> list[str]:
    domain = args[0] if args else "ejemplo.com"
    # Validar formato básico de dominio — solo caracteres seguros
    if not re.match(r'^[a-zA-Z0-9._-]{1,253}$', domain):
        return ["[ERROR] Dominio inválido"]
    ip = random.choice(FAKE_IPS)
    return [
        f"[WHOIS] {domain}",
        "─────────────────────────────────────────",
        f"  Registrar:    GoDaddy LLC",
        f"  Created:      2019-03-15",
        f"  Expires:      2027-03-15",
        f"  Updated:      2024-11-01",
        f"  Name Server:  ns1.example-dns.com",
        f"  Name Server:  ns2.example-dns.com",
        f"  Registrant:   REDACTED (GDPR privacy guard)",
        f"  IP asociada:  {ip}",
        "─────────────────────────────────────────",
        "  Python: pip install python-whois",
        "  >>> import whois; w = whois.whois('" + domain + "')",
    ]


def _dns(args: list[str]) -> list[str]:
    domain = args[0] if args else "ejemplo.com"
    if not re.match(r'^[a-zA-Z0-9._-]{1,253}$', domain):
        return ["[ERROR] Dominio inválido"]
    ip = random.choice(FAKE_IPS)
    return [
        f"[DNS ENUM] {domain}",
        "─────────────────────────────────────────",
        f"  A      → {ip}",
        f"  AAAA   → 2606:2800:220:1:248:1893:25c8:1946",
        f"  MX     → 10 mail.{domain}",
        f"  TXT    → \"v=spf1 include:_spf.google.com ~all\"",
        f"  TXT    → \"google-site-verification=abc123\"",
        f"  NS     → ns1.example-dns.com",
        f"  CNAME  → www → {domain}",
        "─────────────────────────────────────────",
        "  Python: pip install dnspython",
        "  >>> import dns.resolver",
        f"  >>> dns.resolver.resolve('{domain}', 'A')",
    ]


def _shodan(args: list[str]) -> list[str]:
    ip = args[0] if args else random.choice(FAKE_IPS)
    if not re.match(r'^[\d.]{7,15}$', ip):
        return ["[ERROR] IP inválida"]
    org  = random.choice(FAKE_ORGS)
    ports = random.sample(FAKE_PORTS, k=3)
    return [
        f"[SHODAN SIM] {ip}",
        "─────────────────────────────────────────",
        f"  org:      {org}",
        f"  country:  US / AS15169",
        f"  ports:    {', '.join(str(p) for p in sorted(ports))}",
        f"  443/https TLS 1.3  cert CN={ip}",
        f"  22/ssh    OpenSSH 9.2p1 Ubuntu",
        f"  80/http   nginx/1.24.0",
        "  CVEs:     0 críticas encontradas (datos sintéticos)",
        "─────────────────────────────────────────",
        "  Python: pip install shodan",
        "  >>> import shodan",
        "  >>> api = shodan.Shodan('TU_API_KEY')",
        f"  >>> api.host('{ip}')",
    ]


def _meta(args: list[str]) -> list[str]:
    filename = args[0] if args else "imagen.jpg"
    return [
        f"[METADATA] {filename}",
        "─────────────────────────────────────────",
        "  Make:          Apple",
        "  Model:         iPhone 15 Pro",
        "  Software:      18.1",
        "  DateTime:      2024-11-20 14:32:07",
        "  GPS Lat:       19.4326° N  ← ALERTA: ubicación expuesta",
        "  GPS Lon:       99.1332° W",
        "  GPS Alt:       2240m",
        "─────────────────────────────────────────",
        "  RIESGO: Esta imagen revela la ubicación del autor.",
        "  Sanitizar antes de publicar: exiftool -all= imagen.jpg",
        "  Python: pip install exifread Pillow",
        "  >>> import exifread",
        "  >>> tags = exifread.process_file(open('" + filename + "', 'rb'))",
    ]


def _nmap(args: list[str]) -> list[str]:
    target = args[0] if args else "192.168.1.1"
    return [
        f"[NMAP SIM] {target}  (simulación — sin tráfico real)",
        "─────────────────────────────────────────",
        "  PORT     STATE  SERVICE  VERSION",
        "  22/tcp   open   ssh      OpenSSH 9.2",
        "  80/tcp   open   http     nginx 1.24",
        "  443/tcp  open   https    nginx 1.24",
        "  3306/tcp closed mysql",
        "─────────────────────────────────────────",
        "  OPSEC: Nmap activo deja rastro en logs del target.",
        "  En producción usa: -sS (SYN scan) con VPN activa.",
        "  Python: pip install python-nmap",
    ]


def _help(_: list[str]) -> list[str]:
    return [
        "Comandos disponibles:",
        "  help              — muestra esta ayuda",
        "  dork <query>      — construir y analizar Google dork",
        "  whois <dominio>   — simular whois lookup",
        "  dns <dominio>     — enumeración DNS simulada",
        "  shodan <ip>       — consulta Shodan (sin tráfico real)",
        "  meta <archivo>    — extracción de metadatos EXIF",
        "  nmap <ip>         — escaneo de puertos (simulado)",
        "  clear             — limpiar terminal",
        "",
        "Todos los comandos son simulaciones seguras.",
        "Para código Python real usa los módulos del temario.",
    ]


HANDLERS = {
    "help":   _help,
    "dork":   _dork,
    "whois":  _whois,
    "dns":    _dns,
    "shodan": _shodan,
    "meta":   _meta,
    "nmap":   _nmap,
}


def run_sandbox(cmd: LabCommandIn) -> LabResultOut:
    handler = HANDLERS.get(cmd.command)

    if not handler:
        return LabResultOut(
            output=[f"Comando no reconocido: '{cmd.command}'. Escribe 'help'."],
            xp_earned=0,
            objectives_completed=[],
            is_error=True,
        )

    output = handler(cmd.args)
    objective = OBJECTIVE_MAP.get(cmd.command)
    xp = 5 if cmd.command != "help" else 0

    return LabResultOut(
        output=output,
        xp_earned=xp,
        objectives_completed=[objective] if objective else [],
        is_error=False,
    )
