#!/usr/bin/env python3
"""Assemble the English overview: the Russian page's head and styles + en_body.html + English diagrams.

Usage: python3 build_en.py   (after make_en_diagrams.py)
"""
import os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ru = open(os.path.join(HERE, '1even-platform-overview.html')).read()
head = ru[:ru.index('<!-- 01 COVER -->')]
head = head.replace('<html lang="ru">', '<html lang="en">')
head = re.sub(r'<title>.*?</title>', '<title>1even Platform — an AI agent for every team</title>', head, count=1)
body = open(os.path.join(HERE, 'en_body.html')).read()
for key, name in (('{{SVG_REQUEST}}', 'request-path.en.svg'), ('{{SVG_MEMORY}}', 'memory.en.svg')):
    svg = open(os.path.join(HERE, name)).read()
    svg = re.sub(r'width="\d+" height="\d+" role', 'style="display:block;width:100%;height:auto;max-height:150mm" role', svg, count=1)
    assert key in body
    body = body.replace(key, svg)
out = os.path.join(HERE, '1even-platform-overview.en.html')
open(out, 'w').write(head + body)
left = re.findall('[А-Яа-яЁё]+', re.sub(r'<style.*?</style>', '', head + body, flags=re.S))
print('written', os.path.basename(out), '| cyrillic words left:', left[:10])
