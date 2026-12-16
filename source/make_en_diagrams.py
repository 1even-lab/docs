#!/usr/bin/env python3
"""Build the English diagrams from the Russian generators.

Every Russian string literal in gen_diagram.py / gen_memory_diagram.py is replaced by
its English counterpart from the table below; a literal with no translation stops the
build, so the two languages cannot drift apart silently.

Usage: python3 make_en_diagrams.py   (run from this folder)
"""
import os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))

EN = {
    # ---- request path ----
    "Запрос": "Request", "Люди": "People", "веб-интерфейс": "web UI", "Без человека": "Unattended",
    "расписание": "schedule", "алерт": "alert",
    "Модель может работать на стороне клиента. Права и журнал всегда на платформе.":
        "The model may run on the client side. Permissions and the audit log always stay on the platform.",
    "Периметр": "Perimeter", "Вход": "Sign-in",
    "Корпоративный SSO. MFA и политика устройств остаются у вас.": "Corporate SSO. MFA and device policy stay with you.",
    "Токен": "Token",
    "Открывает одну плоскость: REST, /mcp или раннер проекта.": "Opens one plane: REST, /mcp or a project runner.",
    "Сеть": "Network",
    "Платформа доступна из вашей сети или через туннель.": "The platform is reachable from your network or through a tunnel.",
    "1even Platform · внутри вашей сети": "1even Platform · inside your network",
    "Кто спрашивает": "Who is asking", "Роль в организации": "Organisation role", "Уровень на проекте": "Project level",
    "Нужны и роль, и уровень.": "Both the role and the level are required.",
    "Роль в хранилище": "Warehouse role",
    "Какие строки вернутся, решают гранты хранилища.": "Warehouse grants decide which rows come back.",
    "Отказ по умолчанию": "Deny by default",
    "Нет человека, проекта или уровня: вызов отклоняется.": "No person, project or level: the call is refused.",
    "Как выполняется работа": "How the work runs", "Режим 1": "Mode 1", "Разговорная петля": "Conversation loop",
    "Менеджер с инструментами чтения: метрики, SQL, логи пайплайнов, вики, репозиторий. Записать он не может, может предложить.":
        "A manager agent with read tools: metrics, SQL, pipeline logs, wiki, repository. It cannot write; it can propose.",
    "чтение": "read", "одобрение": "approval", "исполнитель": "executor",
    "Режим 2": "Mode 2", "Графы": "Graphs",
    "Фиксированные сценарии: анализ, отчёты, дайджесты, проверки качества, синхронизации.":
        "Fixed workflows: analysis, reports, digests, data quality checks, syncs.",
    "Режим 3": "Mode 3", "Роутер /mcp": "Router /mcp",
    "Рассуждает модель клиента. Платформа проверяет права, подставляет ключи и возвращает данные вместе со знанием о них.":
        "The client's model does the reasoning. The platform checks permissions, injects keys and returns data together with the knowledge about it.",
    "Гейт": "Gate", "права на каждый вызов": "permissions on every call",
    "проект, которого касается вызов": "the project the call touches",
    "ключ из Vault, на сервере": "key from Vault, server-side", "запись в журнал": "audit log entry",
    "Агент видит имена ключей. Значения в модель не попадают.": "The agent sees key names. Values never reach the model.",
    "Знание": "Knowledge", "Что агент знает до ответа": "What the agent knows before it answers",
    "Карта данных проекта, каталог метрик, память и скиллы. Под задачу собирается небольшой блок. Записи, предложенные моделью, утверждает человек.":
        "The project data map, metric catalogue, memory and skills. A small block is assembled for each task. Records proposed by the model are approved by a person.",
    "Журнал": "Audit log", "Что записывается": "What is recorded",
    "Шаги агента, вызовы инструментов, одобрения и оценка результата.": "Agent steps, tool calls, approvals and outcome reviews.",
    "знание под задачу": "knowledge for the task", "каждый вызов": "every call", "Ваши системы": "Your systems",
    "Чтение идёт сразу. Запись выполняется после одобрения человека.": "Reads run directly. Writes run after a person approves.",
    "ответ возвращается: тред в чате · канал Slack · личные сообщения · PDF · страница отчёта":
        "the answer comes back: chat thread · Slack channel · direct message · PDF · report page",
    "Путь запроса через 1even Platform": "How a request travels through 1even Platform",
    # ---- memory ----
    "Источники": "Sources", "Человек": "A person",
    "Записывает в интерфейсе, из чата или из Claude. Перед записью платформа ищет похожее среди уже сохранённого.":
        "Writes in the UI, from chat or from Claude. Before saving, the platform looks for similar records.",
    "Активна сразу": "Active at once", "Разбор завершённой задачи": "Review of a finished task",
    "Модель читает переписку и выделяет до пяти записей, которые пригодятся снова.":
        "The model reads the conversation and extracts up to five records worth keeping.",
    "Только кандидат": "Candidate only", "Вики": "Wiki",
    "Импортируются страницы из списка разрешённых. Остальные платформа не читает.":
        "Pages from an allowlist are imported. The platform does not read the rest.",
    "Репозиторий": "Repository",
    "Конвенции команды, скиллы и описания метрик в виде кода.": "Team conventions, skills and metric definitions as code.",
    "Хранилище": "Warehouse",
    "Таблицы и комментарии к ним становятся каталогом данных. Это карта того, что есть, отдельно от памяти.":
        "Tables and their comments become the data catalogue. It is a map of what exists, kept apart from memory.",
    "Ревью": "Review", "Ежедневная проверка": "Daily check",
    "Дубли и шум убираются автоматически. Остальные записи автоматически получают предварительную оценку: принять, отклонить, не уверен.":
        "Duplicates and noise are removed automatically. The remaining records get an automatic preliminary verdict: accept, reject, unsure.",
    "Решение человека": "A person decides",
    "Запись утверждает сотрудник с ролью data_steward. Эта роль не может запускать задачи.":
        "A record is approved by someone with the data_steward role. That role cannot run tasks.",
    "Можно ли вынести из проекта": "Can it leave the project",
    "По умолчанию нельзя. Переносимыми бывают процедуры, уроки, конвенции и скиллы.":
        "Not by default. Only procedures, lessons, conventions and skills can be portable.",
    "Память проекта": "Project memory", "Тип записи": "Record type", "Кто может читать": "Who can read",
    "один человек · проект · вся компания": "one person · project · whole company",
    "Состояние": "State",
    "Агент получает только записи в состоянии active.": "The agent only receives records in the active state.",
    "Привязка": "Binding",
    "Запись можно привязать к таблице, метрике или значению. Она приходит с каждым ответом, который их затрагивает.":
        "A record can be bound to a table, a metric or a value. It then comes with every answer that touches them.",
    "Происхождение": "Provenance", "Источник, задача, владелец и хэш текста.": "Source, task, owner and a hash of the text.",
    "Выдача под задачу": "Retrieval for a task", "Что входит в блок": "What goes into the block",
    "карта данных проекта": "project data map", "знание проекта": "project knowledge", "знание компании": "company knowledge",
    "Как отбирается": "How it is selected",
    "Учитываются слова вопроса, агент и инструмент, смысловая близость. Фильтр доступа применяется до ранжирования.":
        "The words of the question, the agent and tool, and semantic similarity all count. The access filter runs before ranking.",
    "Передаётся целиком": "Always passed in full",
    "Привязанные записи и обязательные конвенции. Без них ответ был бы неверным.":
        "Bound records and mandatory conventions. Without them the answer would be wrong.",
    "Ограничение размера": "Size limit",
    "У блока жёсткий предел. Скиллы входят указателями, текст загружается по запросу. Переписка в блок не попадает.":
        "The block has a hard limit. Skills go in as pointers and their text loads on request. Conversations are never included.",
    "Кто получает": "Who receives it", "Агенты платформы": "Platform agents",
    "Блок приходит вместе с задачей, до начала ответа.": "The block arrives with the task, before the answer starts.",
    "Claude по /mcp": "Claude over /mcp",
    "Ищет в памяти, загружает скилл, сохраняет разговор как кандидата.": "Searches memory, loads a skill, saves a conversation as a candidate.",
    "Инструменты данных": "Data tools",
    "Возвращают строки вместе с записями, которые их поясняют.": "Return rows together with the records that explain them.",
    "Роутер проектов": "Project router",
    "По картам данных решает, к какому проекту относится вопрос.": "Uses the data maps to decide which project a question belongs to.",
    "запись человека попадает в память сразу, минуя очередь": "a person's record goes straight into memory, skipping the queue",
    "Пакет знаний": "Knowledge pack", "Единственный путь наружу": "The only way out",
    "Администратор выгружает только утверждённые переносимые записи уровня компании. Каждую повторно проверяет фильтр на названия проектов. Если фильтр не может собрать список названий, выгрузка не выполняется.":
        "An administrator exports only approved, portable, company-level records. A filter checks each one again for project names. If the filter cannot build the list of names, the export does not run.",
    "Телеметрия": "Telemetry", "Что агенту показали": "What the agent was shown",
    "По каждой выдаче записано, что было предложено и что загружено. Качество отбора проверяется на эталонном наборе вопросов.":
        "Each retrieval records what was offered and what was loaded. Selection quality is tested against a reference set of questions.",
    "завершённая задача даёт новых кандидатов": "a finished task yields new candidates",
    "каждая выдача": "every retrieval",
    "Как устроена память 1even Platform": "How memory works in 1even Platform",
}

CYR = re.compile('[А-Яа-яЁё]')
missing = []


def tr(m):
    s = m.group(1)
    if not CYR.search(s):
        return m.group(0)
    if s not in EN:
        missing.append(s)
        return m.group(0)
    return '"' + EN[s].replace('"', '\\"') + '"'


for src, out in (('gen_diagram.py', 'request-path.en.svg'), ('gen_memory_diagram.py', 'memory.en.svg')):
    code = open(os.path.join(HERE, src)).read()
    code = re.sub(r'"((?:[^"\\\n]|\\.)*)"', tr, code)
    if missing:
        print('no translation for:', *missing, sep='\n  ')
        sys.exit(1)
    gen = os.path.join(HERE, src.replace('.py', '_en.py'))
    open(gen, 'w').write(code)
    subprocess.run([sys.executable, gen, os.path.join(HERE, out)], check=True, cwd=HERE)
    left = CYR.findall(open(os.path.join(HERE, out)).read())
    print(out, 'cyrillic characters left:', len(left))
