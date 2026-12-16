#!/usr/bin/env python3
"""Draw the memory diagram for the overview (RU labels).

Usage: python3 gen_memory_diagram.py <out.svg>
"""
import sys
from diagram_lib import *  # noqa: F401,F403

W, TOP, GAP = 1480, 96, 34
widths = [250, 226, 280, 290, 258]
xs = [20]
for w in widths[:-1]:
    xs.append(xs[-1] + w + GAP)
(sx, gx, stx, rx, dx), (sw, gw, stw, rw, dw) = xs, widths

# ---- 1. sources ----------------------------------------------------------
label(sx, TOP - 12, "Источники")
y = card(sx, TOP, sw, title="Человек", body="Записывает в интерфейсе, из чата или из Claude. Перед записью платформа ищет похожее среди уже сохранённого.", foot="Активна сразу")
person_bottom = y
y = card(sx, y + 10, sw, title="Разбор завершённой задачи", body="Модель читает переписку и выделяет до пяти записей, которые пригодятся снова.", foot="Только кандидат", foot_fill=MUTE)
y = card(sx, y + 10, sw, title="Вики", body="Импортируются страницы из списка разрешённых. Остальные платформа не читает.")
y = card(sx, y + 10, sw, title="Репозиторий", body="Конвенции команды, скиллы и описания метрик в виде кода.")
y = card(sx, y + 10, sw, title="Хранилище", body="Таблицы и комментарии к ним становятся каталогом данных. Это карта того, что есть, отдельно от памяти.", dash="5 5", fill="none", stroke=LINE2)
src_bottom = y

# ---- 2. gate -------------------------------------------------------------
label(gx, TOP - 12, "Ревью", LIME)
at = mark()
y = card(gx + 12, TOP + 14, gw - 24, title="Ежедневная проверка", body="Дубли и шум убираются автоматически. Остальные записи автоматически получают предварительную оценку: принять, отклонить, не уверен.")
y = card(gx + 12, y + 10, gw - 24, title="Решение человека", body="Запись утверждает сотрудник с ролью data_steward. Эта роль не может запускать задачи.", stroke=LIME, fill=LIME_FILL)
y = card(gx + 12, y + 10, gw - 24, title="Можно ли вынести из проекта", body="По умолчанию нельзя. Переносимыми бывают процедуры, уроки, конвенции и скиллы.", stroke=VIO, fill=VIO_FILL)
gate_bottom = y + 14
rect(gx, TOP, gw, gate_bottom - TOP, stroke=LIME, fill="rgba(214,255,61,0.025)", rx=16, dash="7 6", sw=1.5, at=at)

# ---- 3. store ------------------------------------------------------------
label(stx, TOP - 12, "Память проекта")
at = mark()
y = card(stx + 12, TOP + 14, stw - 24, lab="Тип записи", mono="fact · glossary · note · procedure · convention · lesson · skill · handoff")
y = card(stx + 12, y + 10, stw - 24, lab="Кто может читать", mono="один человек · проект · вся компания")
y0 = y + 10
a2 = mark()
label(stx + 26, y0 + 22, "Состояние")
chain(stx + 26, y0 + 34, ["candidate", "active", "archived"], hi=(1,))
y = para(stx + 26, y0 + 82, "Агент получает только записи в состоянии active.", stw - 52, size=12) - 4
rect(stx + 12, y0, stw - 24, y - y0, at=a2)
y = card(stx + 12, y + 10, stw - 24, lab="Привязка", body="Запись можно привязать к таблице, метрике или значению. Она приходит с каждым ответом, который их затрагивает.", stroke=LIME, fill=LIME_FILL, lab_fill=LIME)
y = card(stx + 12, y + 10, stw - 24, lab="Происхождение", body="Источник, задача, владелец и хэш текста.")
store_bottom = y + 14
rect(stx, TOP, stw, store_bottom - TOP, fill="url(#inside)", rx=16, at=at)

# ---- 4. retrieval --------------------------------------------------------
# The column sits in its own frame, so the telemetry arrow leaves the whole
# retrieval step rather than its last card.
label(rx, TOP - 12, "Выдача под задачу")
r_at = mark()
ix, iw = rx + 12, rw - 24
y = card(ix, TOP + 14, iw, lab="Что входит в блок", body=None)
yy = y - 2
for i, s_ in enumerate(["карта данных проекта", "знание проекта", "знание компании"], 1):
    text(ix + 14, yy + 6, f"0{i}", size=10, fill=LIME, font=MONO, ls=1)
    text(ix + 42, yy + 6, s_, size=12.5, fill=INK)
    yy += 21
idx = next(i for i, s_ in enumerate(out) if s_.startswith(f'<rect x="{ix}" y="{TOP + 14}"'))
out[idx] = f'<rect x="{ix}" y="{TOP + 14}" width="{iw}" height="{yy - TOP - 12}" rx="12" fill="{CARD}" stroke="{LINE}"/>'
y = yy + 2
y = card(ix, y + 10, iw, lab="Как отбирается", body="Учитываются слова вопроса, агент и инструмент, смысловая близость. Фильтр доступа применяется до ранжирования.")
y = card(ix, y + 10, iw, lab="Передаётся целиком", body="Привязанные записи и обязательные конвенции. Без них ответ был бы неверным.", stroke=LIME, fill=LIME_FILL, lab_fill=LIME)
y = card(ix, y + 10, iw, lab="Ограничение размера", body="У блока жёсткий предел. Скиллы входят указателями, текст загружается по запросу. Переписка в блок не попадает.")
retr_bottom = y + 14
rect(rx, TOP, rw, retr_bottom - TOP, fill="none", rx=16, at=r_at)

# ---- 5. readers ----------------------------------------------------------
label(dx, TOP - 12, "Кто получает")
y = card(dx, TOP, dw, title="Агенты платформы", body="Блок приходит вместе с задачей, до начала ответа.")
agents_mid = (TOP + y) / 2
y = card(dx, y + 10, dw, title="Claude по /mcp", body="Ищет в памяти, загружает скилл, сохраняет разговор как кандидата.")
y = card(dx, y + 10, dw, title="Инструменты данных", body="Возвращают строки вместе с записями, которые их поясняют.")
y = card(dx, y + 10, dw, title="Роутер проектов", body="По картам данных решает, к какому проекту относится вопрос.")
read_bottom = y

# ---- arrows between columns ---------------------------------------------
ay = TOP + 150
arrow(sx + sw + 4, ay, gx - 5, ay, color=MUTE)
arrow(gx + gw + 4, ay, stx - 5, ay)
arrow(stx + stw + 4, ay, rx - 5, ay)
arrow(rx + rw + 4, ay, dx - 5, ay)
# a person's own note skips the queue
path(f"M {sx + sw - 30} {TOP - 5} V 44 H {stx + stw - 30} V {TOP - 6}")
text(gx, 35, "запись человека попадает в память сразу, минуя очередь", size=11, fill=LIME, font=MONO)

# ---- bottom band ---------------------------------------------------------
by = max(src_bottom, gate_bottom, store_bottom, retr_bottom, read_bottom) + 30
pw = gw + GAP + stw
p_end = card(gx, by, pw, lab="Пакет знаний", title="Единственный путь наружу", body="Администратор выгружает только утверждённые переносимые записи уровня компании. Каждую повторно проверяет фильтр на названия проектов. Если фильтр не может собрать список названий, выгрузка не выполняется.")
tw = rw + GAP + dw
t_end = card(rx, by, tw, lab="Телеметрия", title="Что агенту показали", mono="memory_retrievals · memory_skill_loads", body="По каждой выдаче записано, что было предложено и что загружено. Качество отбора проверяется на эталонном наборе вопросов.")
arrow(rx + rw / 2, retr_bottom + 4, rx + rw / 2, by - 5, color=VIO, dash="4 4")
text(rx + rw / 2 + 10, by - 12, "каждая выдача", size=10.5, fill=VIO, font=MONO)
band_bottom = max(p_end, t_end)

# ---- finished work feeds the queue again --------------------------------
ly = band_bottom + 26
path(f"M {dx + dw / 2} {band_bottom + 4} V {ly} H {sx + sw / 2} V {src_bottom + 6}", dash=None)
text(gx, ly - 8, "завершённая задача даёт новых кандидатов", size=11, fill=LIME, font=MONO)

save(sys.argv[1], W, ly + 22, "Как устроена память 1even Platform")
