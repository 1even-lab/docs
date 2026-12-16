#!/usr/bin/env python3
"""Draw the request-path diagram for the overview (RU labels).

Usage: python3 gen_diagram.py <out.svg>
Positions are computed, text is wrapped by an average glyph width, so editing a
label does not require moving anything by hand.
"""
import sys
import textwrap
from html import escape

BG, CARD, CARD2, LINE, LINE2 = "#0E1116", "#151A22", "#1A1F29", "#2A3140", "#3A4358"
INK, MUTE, LIME, VIO = "#F2F4F8", "#8B94A7", "#D6FF3D", "#9D9DD6"
HEAD = "'Space Grotesk','Inter',sans-serif"
BODY = "'Inter',sans-serif"
MONO = "'JetBrains Mono',ui-monospace,monospace"

out = []


def rect(x, y, w, h, stroke=LINE, fill=CARD, rx=12, dash=None, sw=1):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')


def text(x, y, s, size=12.5, fill=MUTE, font=BODY, weight=400, anchor="start", ls=0):
    extra = f' letter-spacing="{ls}"' if ls else ""
    out.append(f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"{extra}>{escape(s)}</text>')


def label(x, y, s, fill=MUTE):
    text(x, y, s.upper(), size=10, fill=fill, font=MONO, ls=1.4)


def wrap(s, w, size, mono=False):
    per = size * (0.61 if mono else 0.535)
    return textwrap.wrap(s, max(8, int(w / per)), break_long_words=False)


def para(x, y, s, w, size=12.5, fill=MUTE, lh=None, font=BODY, mono=False):
    lh = lh or round(size * 1.42)
    for ln in wrap(s, w, size, mono):
        text(x, y, ln, size=size, fill=fill, font=font)
        y += lh
    return y


def card(x, y, w, lab=None, title=None, body=None, mono=None, stroke=LINE, fill=CARD, lab_fill=MUTE):
    """A card whose height follows its content. Returns the y just below it."""
    start = len(out)
    cy = y + 22
    if lab:
        label(x + 14, cy, lab, lab_fill)
        cy += 20
    if title:
        for ln in wrap(title, w - 28, 15):
            text(x + 14, cy + 2, ln, size=15, fill=INK, font=HEAD, weight=700)
            cy += 20
        cy += 2
    if mono:
        cy = para(x + 14, cy, mono, w - 28, size=11, fill=INK, font=MONO, mono=True, lh=17)
        cy += 2
    if body:
        cy = para(x + 14, cy, body, w - 28)
    h = cy - y - 2
    out.insert(start, "")  # placeholder so the rect is drawn under the text
    saved = out[start + 1:]
    del out[start:]
    rect(x, y, w, h, stroke=stroke, fill=fill)
    out.extend(saved)
    return y + h


def arrow(x1, y1, x2, y2, color=LIME, dash=None, sw=1.4):
    m = "arl" if color == LIME else ("arv" if color == VIO else "arm")
    d = f' stroke-dasharray="{dash}"' if dash else ""
    out.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{sw}" marker-end="url(#{m})"{d}/>')


def path(d, color=LIME, dash=None, sw=1.4):
    m = "arl" if color == LIME else ("arv" if color == VIO else "arm")
    dd = f' stroke-dasharray="{dash}"' if dash else ""
    out.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}" marker-end="url(#{m})"{dd}/>')


def chain(x, y, items, hi=()):
    """A row of small step boxes joined by arrows. Returns the right edge."""
    for i, s in enumerate(items):
        w = round(len(s) * 6.3 + 14)
        rect(x, y, w, 26, stroke=(LIME if i in hi else LINE2), fill=CARD2, rx=7)
        text(x + w / 2, y + 17, s, size=10.5, fill=INK, font=MONO, anchor="middle")
        x += w
        if i < len(items) - 1:
            arrow(x + 2, y + 13, x + 12, y + 13, color=MUTE, sw=1.1)
            x += 14
    return x


W, TOP = 1480, 96

# ---- clients -------------------------------------------------------------
cx, cw = 20, 158
label(cx, TOP - 12, "Запрос")
y = TOP
cy0 = y
rect(cx, y, cw, 226)
label(cx + 14, y + 22, "Люди")
yy = y + 44
for s in ["Slack", "веб-интерфейс", "Claude Desktop", "Claude Code", "REST API"]:
    text(cx + 14, yy, s, size=12, fill=INK, font=MONO)
    yy += 21
label(cx + 14, yy + 12, "Без человека")
yy += 34
for s in ["расписание", "алерт"]:
    text(cx + 14, yy, s, size=12, fill=INK, font=MONO)
    yy += 21
para(cx, y + 250, "Модель может работать на стороне клиента. Права и журнал всегда на платформе.", cw, size=11.5, fill=VIO)

# ---- perimeter -----------------------------------------------------------
px, pw = 204, 196
label(px, TOP - 12, "Периметр", LIME)
py = TOP + 14
y = card(px + 12, py, pw - 24, title="Вход", body="Корпоративный SSO. MFA и политика устройств остаются у вас.", stroke=LIME, fill="rgba(214,255,61,0.04)")
y = card(px + 12, y + 10, pw - 24, title="Токен", body="Открывает одну плоскость: REST, /mcp или раннер проекта.")
y = card(px + 12, y + 10, pw - 24, title="Сеть", body="Платформа доступна из вашей сети или через туннель.")
out.insert(0, f'<rect x="{px}" y="{TOP}" width="{pw}" height="{y + 14 - TOP}" rx="16" fill="rgba(214,255,61,0.025)" stroke="{LIME}" stroke-width="1.5" stroke-dasharray="7 6"/>')
arrow(cx + cw + 4, TOP + 134, px - 5, TOP + 134, color=MUTE)

# ---- platform container --------------------------------------------------
gx, gw = 428, 878                      # container
rx_, rw = gx + 16, 184                 # rights
mx, mw = rx_ + rw + 34, 418            # modes
tx, tw = mx + mw + 34, gw - 16 - (mx + mw + 34 - gx)   # gate
sx, sw_ = gx + gw + 26, W - 20 - (gx + gw + 26)        # systems (outside)
cont_at = len(out)
label(gx + 16, TOP - 12 + 0, "1even Platform · внутри вашей сети", LIME)
arrow(px + pw + 4, TOP + 134, rx_ - 5, TOP + 134)

# rights
ry = TOP + 14
label(rx_, ry + 12, "Кто спрашивает")
y = card(rx_, ry + 24, rw, title="Роль в организации", mono="viewer · user · data_analyst · developer · devops · data_steward · admin")
y = card(rx_, y + 10, rw, title="Уровень на проекте", mono="none < read < write", body="Нужны и роль, и уровень.")
y = card(rx_, y + 10, rw, title="Роль в хранилище", body="Какие строки вернутся, решают гранты хранилища.")
y = card(rx_, y + 10, rw, title="Отказ по умолчанию", body="Нет человека, проекта или уровня: вызов отклоняется.", stroke=VIO, fill="rgba(157,157,214,0.05)")
rights_bottom = y

# modes
label(mx, ry + 12, "Как выполняется работа")
my = ry + 24
mode_mid = []
# mode 1
m0 = my
start = len(out)
label(mx + 14, my + 22, "Режим 1", LIME)
text(mx + 14, my + 44, "Разговорная петля", size=15, fill=INK, font=HEAD, weight=700)
yy = para(mx + 14, my + 64, "Менеджер с инструментами чтения: метрики, SQL, логи пайплайнов, вики, репозиторий. Записать он не может, может предложить.", mw - 28)
chain(mx + 14, yy + 2, ["чтение", "propose_*", "одобрение", "исполнитель", "Draft MR"], hi=(2,))
m1 = yy + 2 + 26 + 14
out.insert(start, f'<rect x="{mx}" y="{m0}" width="{mw}" height="{m1 - m0}" rx="12" fill="{CARD}" stroke="{LIME}"/>')
mode_mid.append((m0 + m1) / 2)
# mode 2
m0 = m1 + 12
start = len(out)
label(mx + 14, m0 + 22, "Режим 2", LIME)
text(mx + 14, m0 + 44, "Графы", size=15, fill=INK, font=HEAD, weight=700)
yy = para(mx + 14, m0 + 64, "Фиксированные сценарии: анализ, отчёты, дайджесты, проверки качества, синхронизации.", mw - 28)
chain(mx + 14, yy + 2, ["triage", "analyst", "review", "artifact"], hi=(3,))
m1 = yy + 2 + 26 + 14
out.insert(start, f'<rect x="{mx}" y="{m0}" width="{mw}" height="{m1 - m0}" rx="12" fill="{CARD}" stroke="{LINE}"/>')
mode_mid.append((m0 + m1) / 2)
# mode 3
m0 = m1 + 12
start = len(out)
label(mx + 14, m0 + 22, "Режим 3", LIME)
text(mx + 14, m0 + 44, "Роутер /mcp", size=15, fill=INK, font=HEAD, weight=700)
yy = para(mx + 14, m0 + 64, "Рассуждает модель клиента. Платформа проверяет права, подставляет ключи и возвращает данные вместе со знанием о них.", mw - 28)
text(mx + 14, yy + 12, "query_metric · clickhouse_query · memory_search", size=10.5, fill=INK, font=MONO)
m1 = yy + 12 + 16
out.insert(start, f'<rect x="{mx}" y="{m0}" width="{mw}" height="{m1 - m0}" rx="12" fill="{CARD}" stroke="{LINE}"/>')
mode_mid.append((m0 + m1) / 2)
modes_bottom = m1
arrow(rx_ + rw + 4, mode_mid[0], mx - 5, mode_mid[0])

# gate
label(tx, ry + 12, "Гейт")
y = card(tx, ry + 24, tw, title="mcp_call", body=None, stroke=VIO, fill="rgba(157,157,214,0.05)")
gy = y + 6
start = len(out)
for s in ["права на каждый вызов", "проект, которого касается вызов", "ключ из Vault, на сервере", "запись в журнал"]:
    for ln in wrap(s, tw - 40, 12):
        text(tx + 26, gy + 4, ln, size=12, fill=MUTE)
        gy += 17
    out.append(f'<circle cx="{tx + 17}" cy="{gy - 17 * len(wrap(s, tw - 40, 12)) }" r="2" fill="{VIO}"/>')
    gy += 4
# redraw the gate card to wrap the list too
gate_top = ry + 24
out.append("")
gate_h = gy - gate_top + 8
idx = next(i for i, s in enumerate(out) if s.startswith(f'<rect x="{tx}" y="{gate_top}"'))
out[idx] = f'<rect x="{tx}" y="{gate_top}" width="{tw}" height="{gate_h}" rx="12" fill="rgba(157,157,214,0.05)" stroke="{VIO}"/>'
y = card(tx, gate_top + gate_h + 10, tw - 30, title="Vault", body="Агент видит имена ключей. Значения в модель не попадают.")
gate_bottom = y
gate_mid = gate_top + gate_h / 2
for m in mode_mid:
    path(f"M {mx + mw + 4} {m} H {mx + mw + 17} V {gate_mid} H {tx - 5}" if abs(m - gate_mid) > 2 else f"M {mx + mw + 4} {m} H {tx - 5}")

# bottom band: knowledge + journal
by = max(rights_bottom, modes_bottom, gate_bottom) + 34
kw = rw + 34 + 210
ky = card(rx_, by, kw, lab="Знание", title="Что агент знает до ответа", body="Карта данных проекта, каталог метрик, память и скиллы. Под задачу собирается небольшой блок. Записи, предложенные моделью, утверждает человек.", stroke=LIME, fill="rgba(214,255,61,0.04)", lab_fill=LIME)
jx = rx_ + kw + 16
jw = gx + gw - 16 - jx
jy = card(jx, by, jw, lab="Журнал", title="Что записывается", mono="agent_interactions · agent_audit · approvals · work_outcomes", body="Шаги агента, вызовы инструментов, одобрения и оценка результата.")
band_bottom = max(ky, jy)
arrow(mx + 90, by - 4, mx + 90, modes_bottom + 5)
text(mx + 98, by - 12, "знание под задачу", size=10.5, fill=LIME, font=MONO)
arrow(tx + tw - 14, gate_top + gate_h + 4, tx + tw - 14, by - 5, color=VIO, dash="4 4")
text(tx + tw - 22, by - 12, "каждый вызов", size=10.5, fill=VIO, font=MONO, anchor="end")

cont_bottom = band_bottom + 18
out.insert(cont_at, f'<rect x="{gx}" y="{TOP}" width="{gw}" height="{cont_bottom - TOP}" rx="18" fill="url(#inside)" stroke="{LINE}"/>')

# ---- systems (outside) ---------------------------------------------------
label(sx, TOP - 12, "Ваши системы")
sy = gate_top
rect(sx, sy, sw_, 214)
yy = sy + 28
for s in ["ClickHouse", "DuckDB", "Airflow", "GitLab", "Outline", "Asana", "Slack"]:
    text(sx + 14, yy, s, size=12, fill=INK, font=MONO)
    yy += 25
para(sx, sy + 238, "Чтение идёт сразу. Запись выполняется после одобрения человека.", sw_, size=11.5)
arrow(tx + tw + 4, gate_mid, sx - 5, gate_mid)

# ---- the answer comes back ----------------------------------------------
ax = mx + mw / 2
path(f"M {ax} {my - 4} V 40 H {cx + cw / 2} V {cy0 - 22}")
text(px + pw + 30, 31, "ответ возвращается: тред в чате · канал Slack · личные сообщения · PDF · страница отчёта", size=11, fill=LIME, font=MONO)

H = cont_bottom + 20
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Путь запроса через 1even Platform">
<defs>
  <linearGradient id="inside" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="rgba(214,255,61,0.05)"/><stop offset="0.55" stop-color="rgba(157,157,214,0.03)"/><stop offset="1" stop-color="rgba(157,157,214,0.015)"/></linearGradient>
  <marker id="arl" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="{LIME}"/></marker>
  <marker id="arm" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="{MUTE}"/></marker>
  <marker id="arv" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="{VIO}"/></marker>
</defs>
{chr(10).join(s for s in out if s)}
</svg>
'''
open(sys.argv[1], "w").write(svg)
print(f"{W}x{H}")
