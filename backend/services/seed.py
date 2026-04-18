"""
Seed de datos iniciales.
Se ejecuta en cada arranque pero es idempotente — si los datos ya existen no los duplica.
"""
from sqlalchemy import select
from models.database import AsyncSessionLocal
from models.models import User, Module, Question, QuestionOption, Role, Difficulty
from services.security import hash_password


USERS = [
    {"email": "admin@osint.dev",   "username": "admin_root",  "password": "Admin123!",   "role": Role.admin,   "xp": 5000},
    {"email": "student@osint.dev", "username": "analyst_01",  "password": "Student1!",   "role": Role.student, "xp": 340},
    {"email": "guest@osint.dev",   "username": "guest_user",  "password": "Guest123!",   "role": Role.guest,   "xp": 0},
]

MODULES = [
    {
        "slug": "google-dorks",
        "title": "Google Dorks & búsqueda avanzada",
        "description": "Operadores avanzados para indexar información pública. Construcción de dorks con Python.",
        "difficulty": Difficulty.beginner,
        "xp_reward": 100,
        "required_role": Role.student,
        "order": 1,
    },
    {
        "slug": "osint-redes-sociales",
        "title": "OSINT en redes sociales",
        "description": "Recolección de datos de perfiles, grafos de relaciones y análisis de metadatos.",
        "difficulty": Difficulty.intermediate,
        "xp_reward": 150,
        "required_role": Role.student,
        "order": 2,
    },
    {
        "slug": "shodan-censys",
        "title": "Shodan & Censys recon",
        "description": "Búsqueda de dispositivos expuestos, banners, puertos y certificados SSL con APIs.",
        "difficulty": Difficulty.intermediate,
        "xp_reward": 200,
        "required_role": Role.student,
        "order": 3,
    },
    {
        "slug": "dns-dominios",
        "title": "DNS & enumeración de dominios",
        "description": "Amass, Subfinder y técnicas de enumeración DNS pasiva con Python.",
        "difficulty": Difficulty.advanced,
        "xp_reward": 250,
        "required_role": Role.student,
        "order": 4,
    },
    {
        "slug": "metadatos",
        "title": "Análisis de metadatos",
        "description": "ExifTool, PDFs y documentos Office. Extracción de metadatos con Python puro.",
        "difficulty": Difficulty.advanced,
        "xp_reward": 300,
        "required_role": Role.student,
        "order": 5,
    },
]

QUESTIONS = [
    # ── Módulo 1: Google Dorks ──────────────────────────────────────
    {
        "module_slug": "google-dorks",
        "text": "¿Cuál de las siguientes técnicas se considera OSINT pasivo y minimiza el riesgo de detección por el objetivo?",
        "category": "RECOLECCIÓN PASIVA",
        "xp_reward": 15,
        "options": [
            {"text": "Enviar solicitudes directas al servidor del objetivo para obtener banners de servicios", "is_correct": False, "explanation": "Incorrecto. Contactar directamente el servidor es OSINT activo y genera registros en los logs del objetivo."},
            {"text": "Consultar bases de datos públicas de registros DNS sin interactuar con el sistema objetivo", "is_correct": True,  "explanation": "Correcto. El OSINT pasivo consulta fuentes externas (Shodan, WHOIS, DNS público) sin generar tráfico hacia el objetivo, evitando alertar sus sistemas de detección."},
            {"text": "Realizar escaneos de puertos con Nmap sobre el rango IP del objetivo", "is_correct": False, "explanation": "Incorrecto. Nmap genera tráfico directo al objetivo, es una técnica activa que puede ser detectada."},
            {"text": "Intentar conexión SSH para verificar la versión del servicio", "is_correct": False, "explanation": "Incorrecto. Conectarse a SSH es activo y puede constituir acceso no autorizado según la jurisdicción."},
        ],
    },
    {
        "module_slug": "google-dorks",
        "text": "¿Qué operador de Google Dork permite buscar archivos PDF con la palabra 'confidential' en un dominio específico?",
        "category": "OPERADORES AVANZADOS",
        "xp_reward": 15,
        "options": [
            {"text": 'inurl:confidential filetype:pdf site:ejemplo.com', "is_correct": False, "explanation": "Casi correcto, pero inurl: busca en la URL, no garantiza que 'confidential' aparezca en el contenido del documento."},
            {"text": 'site:ejemplo.com filetype:pdf "confidential"',      "is_correct": True,  "explanation": "Correcto. site: limita el dominio, filetype: el tipo de archivo y las comillas garantizan búsqueda exacta de la frase en el contenido."},
            {"text": 'domain:ejemplo.com type:pdf contains:confidential', "is_correct": False, "explanation": "Incorrecto. Los operadores domain:, type: y contains: no son válidos en Google."},
            {"text": 'ext:pdf host:ejemplo.com keyword:confidential',     "is_correct": False, "explanation": "Incorrecto. ext: y host: no son operadores de Google; son usados en otros motores como Shodan."},
        ],
    },
    {
        "module_slug": "google-dorks",
        "text": "Analiza este fragmento Python. ¿Qué vulnerabilidad de seguridad presenta?",
        "category": "PYTHON SEGURO",
        "code_snippet": "import subprocess\n\ndef lookup_domain(domain):\n    result = subprocess.run(\n        f\"whois {domain}\",\n        shell=True, capture_output=True\n    )\n    return result.stdout",
        "xp_reward": 20,
        "options": [
            {"text": "El código usa subprocess innecesariamente para algo que se puede hacer con requests", "is_correct": False, "explanation": "Incorrecto. El problema no es usar subprocess, sino cómo se usa."},
            {"text": "Inyección de comandos (Command Injection) por usar shell=True con input sin sanitizar", "is_correct": True,  "explanation": "Correcto. Si domain='google.com; rm -rf /', el comando se ejecutará completo. Solución: ['whois', domain] con shell=False."},
            {"text": "El módulo subprocess está deprecado en Python 3.11+", "is_correct": False, "explanation": "Incorrecto. subprocess está vigente y es la forma recomendada de ejecutar procesos externos en Python."},
            {"text": "La función no tiene manejo de excepciones para errores de red", "is_correct": False, "explanation": "Parcialmente válido, pero no es la vulnerabilidad principal. La falta de manejo de errores es un problema de robustez, no de seguridad crítica."},
        ],
    },
    # ── Módulo 2: Redes Sociales ───────────────────────────────────
    {
        "module_slug": "osint-redes-sociales",
        "text": "¿Cuál es la práctica de OPSEC más crítica al realizar una investigación OSINT como pentester?",
        "category": "OPSEC & ANONIMATO",
        "xp_reward": 15,
        "options": [
            {"text": "Usar siempre el mismo alias en todas las plataformas para tener coherencia", "is_correct": False, "explanation": "Incorrecto. Un alias único en múltiples plataformas permite correlacionar todas tus acciones fácilmente."},
            {"text": "Documentar cada acción realizada para el informe final", "is_correct": False, "explanation": "Documentar es buena práctica pero no es la medida de OPSEC más crítica."},
            {"text": "Separar completamente la infraestructura de investigación de tu identidad real (sock puppets, VMs, VPN/Tor)", "is_correct": True,  "explanation": "Correcto. La separación de infraestructura es el pilar de OPSEC. VMs con snapshots, identidades sintéticas y VPN evitan que el objetivo vincule la investigación con tu identidad real."},
            {"text": "Realizar las investigaciones solo en horario laboral", "is_correct": False, "explanation": "Incorrecto. El horario no es relevante para el OPSEC técnico."},
        ],
    },
    # ── Módulo 3: Shodan ──────────────────────────────────────────
    {
        "module_slug": "shodan-censys",
        "text": "¿Qué biblioteca Python es más adecuada para extraer metadatos EXIF de imágenes en OSINT?",
        "category": "METADATOS",
        "xp_reward": 15,
        "options": [
            {"text": "hashlib — genera hashes para identificar imágenes duplicadas", "is_correct": False, "explanation": "Incorrecto. hashlib genera hashes de archivos pero no extrae metadatos EXIF."},
            {"text": "PIL/Pillow con ._getexif() o la librería exifread",             "is_correct": True,  "explanation": "Correcto. Pillow y exifread son estándar para EXIF. Los metadatos pueden revelar GPS, modelo de cámara, software y timestamps."},
            {"text": "struct — para parsear bytes en formato binario",                "is_correct": False, "explanation": "Incorrecto. struct puede leer bytes pero no interpreta el formato EXIF."},
            {"text": "os.stat() — obtiene metadatos del sistema de archivos",         "is_correct": False, "explanation": "Incorrecto. os.stat() da metadatos del sistema operativo (fecha de modificación, tamaño), no EXIF embebido en la imagen."},
        ],
    },
]


async def seed_db():
    async with AsyncSessionLocal() as db:
        # Usuarios
        for u_data in USERS:
            exists = await db.execute(select(User).where(User.email == u_data["email"]))
            if exists.scalar_one_or_none():
                continue
            db.add(User(
                email=u_data["email"],
                username=u_data["username"],
                hashed_pw=hash_password(u_data["password"]),
                role=u_data["role"],
                xp=u_data["xp"],
                is_active=True,
            ))

        await db.commit()

        # Módulos
        module_map: dict[str, str] = {}
        for m_data in MODULES:
            exists = await db.execute(select(Module).where(Module.slug == m_data["slug"]))
            mod = exists.scalar_one_or_none()
            if not mod:
                mod = Module(
                    slug=m_data["slug"],
                    title=m_data["title"],
                    description=m_data["description"],
                    difficulty=m_data["difficulty"],
                    xp_reward=m_data["xp_reward"],
                    required_role=m_data["required_role"],
                    order=m_data["order"],
                    is_published=True,
                )
                db.add(mod)
                await db.flush()
            module_map[m_data["slug"]] = mod.id

        await db.commit()

        # Preguntas y opciones
        for q_data in QUESTIONS:
            module_id = module_map.get(q_data["module_slug"])
            if not module_id:
                continue
            exists = await db.execute(
                select(Question).where(
                    Question.module_id == module_id,
                    Question.text == q_data["text"],
                )
            )
            if exists.scalar_one_or_none():
                continue

            question = Question(
                module_id=module_id,
                text=q_data["text"],
                category=q_data["category"],
                code_snippet=q_data.get("code_snippet"),
                xp_reward=q_data.get("xp_reward", 15),
            )
            db.add(question)
            await db.flush()

            for opt in q_data["options"]:
                db.add(QuestionOption(
                    question_id=question.id,
                    text=opt["text"],
                    is_correct=opt["is_correct"],
                    explanation=opt["explanation"],
                ))

        await db.commit()
