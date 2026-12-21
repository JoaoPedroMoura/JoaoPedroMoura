"""Todo o conteúdo do perfil fica aqui. Edite este arquivo e rode `python profile/gen_assets.py`."""

from datetime import date

USER = "JoaoPedroMoura"

# Paleta de cores: cdb | azul | dotnet | terminal | sunset | synthwave | claro
THEME = "cdb"
NAME = "João Pedro Moura"
LOCATION = "Petrópolis · RJ"

# Frases que o header vai "digitando" em loop
ROLES = [
    "Full Stack Developer · .NET + Next.js",
    "Migrações para .NET 10 e mensageria com RabbitMQ",
    "CI/CD, Docker e VPS de ponta a ponta",
    "Produtos próprios, da ideia ao deploy",
]

# Card "sobre" — vira um objeto C# desenhado no SVG
ABOUT = {
    "Name": "João Pedro Moura",
    "Role": "Full Stack Developer",
    "Since": 2020,
    "Based": "Petrópolis, RJ",
    "Backend": [".NET 10", "ASP.NET Core", "EF Core", "RabbitMQ", "Node.js", "Python"],
    "Frontend": ["Next.js", "React", "TypeScript"],
    "Infra": ["Docker", "Azure DevOps", "GitHub Actions", "VPS"],
    "Data": ["PostgreSQL", "SQL Server", "MySQL", "MongoDB"],
    "Focus": "do banco ao deploy, com ADR e testes",
}

# Números de destaque. O último valor é o índice da cor de destaque da paleta (0 a 3)
HIGHLIGHTS = [
    ("22", "projetos migrados", ".NET 6 → .NET 10", 0),
    ("5→1", "repositórios", "unificados em monorepo", 1),
    ("25", "ADRs", "documentando o Trevo", 2),
    (str(date.today().year - 2020), "anos de .NET", "do Framework ao .NET 10", 3),
]
# Com GH_TOKEN, o número do item "ADRs" vira a contagem real de NNNN-*.md nesta pasta (sem o 0000 template).
# Sem token ou se a API falhar, fica o valor escrito acima.
ADR_SOURCE = ("JoaoPedroMoura/Trevo", "docs/adr")

# Projetos em destaque. "status": producao | evolucao | trabalho | construcao
# "link" é opcional (repositório privado não precisa de link)
PROJECTS = [
    {
        "slug": "trevo",
        "name": "Trevo",
        "tag": "produto próprio · SaaS",
        "status": "evolucao",
        "desc": "Gestão de tarefas e demandas multi-tenant, mais simples e barata. "
                "Fiz sozinho da arquitetura ao deploy.",
        "stack": [".NET 10", "Clean Arch", "PostgreSQL", "Next.js", "Caddy"],
        "link": "https://trevo-site.trinarysolutions.com.br",
    },
    {
        "slug": "plugin-jira",
        "name": "Power BI for Jira",
        "tag": "trabalho · Atlassian Marketplace",
        "status": "trabalho",
        "desc": "App multi-tenant que leva dados do Jira ao Power BI via OData. Migrei 22 "
                "projetos para .NET 10 e troquei o Service Bus por RabbitMQ.",
        "stack": [".NET 10", "RabbitMQ", "Hangfire", "Forge", "Azure DevOps"],
        "link": "",
    },
    {
        "slug": "ranking",
        "name": "Plataforma de Ranking",
        "tag": "projeto paralelo",
        "status": "producao",
        "desc": "Engajamento e ranking para criadoras de conteúdo, com votação em "
                "tempo real, eventos e pagamentos via Pix. Cuido do código e da infra.",
        "stack": [".NET 10", "Next.js", "PostgreSQL", "SignalR", "R2"],
        "link": "",
    },
    {
        "slug": "bots",
        "name": "Bots de Comunidade",
        "tag": "projeto paralelo",
        "status": "producao",
        "desc": "Dois bots em produção para a comunidade da plataforma de ranking: "
                "um no Telegram e outro no Discord.",
        "stack": ["Python", "aiogram", "Redis", "SQLAlchemy", "discord.py"],
        "link": "",
    },
    {
        "slug": "allocation",
        "name": "Allocation",
        "tag": "trabalho · gestão de projetos",
        "status": "trabalho",
        "desc": "Migração de .NET 8 para .NET 10, fila no RabbitMQ, pipelines de CI/CD "
                "e testes automatizados que o legado não tinha.",
        "stack": [".NET 10", "React", "PostgreSQL", "Docker"],
        "link": "",
    },
    {
        "slug": "crm",
        "name": "CRM de Prospecção",
        "tag": "ferramenta interna",
        "status": "producao",
        "desc": "Funil, histórico e lembretes para prospectar negócios bem avaliados "
                "no Google que ainda não têm site.",
        "stack": ["Next.js", "TypeScript", "Prisma", "Playwright", "Vitest"],
        "link": "",
    },
    {
        "slug": "escolar",
        "name": "Sistema Escolar",
        "tag": "projeto para cliente",
        "status": "producao",
        "desc": "Matrículas, rematrículas e documentos para um colégio. "
                "Backend em DDD com ADRs desde o primeiro commit.",
        "stack": [".NET 10", "DDD", "PostgreSQL", "Docker"],
        "link": "",
    },
    {
        "slug": "portal",
        "name": "Portal de Escola de Samba",
        "tag": "projeto para cliente",
        "status": "producao",
        "desc": "Portal institucional de uma escola de samba do Rio, "
                "hospedado em VPS própria.",
        "stack": ["Next.js", "PostgreSQL", "Drizzle", "MinIO", "Nginx"],
        "link": "",
    },
]

# Linha do tempo: (período, título, detalhe)
TIMELINE = [
    ("2020", "Freelancer", "C#, APIs REST e SQL Server"),
    ("2020 – 2021", "WhiteFox", ".NET Framework, .NET Core e WCF"),
    ("2021", "CSP Tech · Estágio", "automações com Power Automate"),
    ("2022", "CSP Tech · Dev", "projetos para clientes em ASP.NET MVC"),
    ("2023 – hoje", "Time de Inovação", "dono do Power BI for Jira e do Allocation"),
]
EDUCATION = [
    ("2017 – 2025", "Tecnologia da Informação e Comunicação", "Faeterj Petrópolis"),
    ("2014 – 2016", "Técnico em Tecnologia da Informação", "Faetec"),
]

RESUME = "curriculo-joao-pedro-moura.pdf"

LINKS = {
    "linkedin": "https://www.linkedin.com/in/joaopedromouraferreira/",
    "site": "https://trinarysolutions.com.br",
    "email": "",     # opcional
}
