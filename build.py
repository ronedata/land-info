# -*- coding: utf-8 -*-
"""
src/ এর টুকরোগুলো জোড়া দিয়ে index.html বানায়।

    python build.py           index.html নতুন করে লেখে
    python build.py --check   কিছু লেখে না; index.html ও src/ না মিললে ব্যর্থ হয়

src/index.template.html এ যে লাইনে `<!-- @include পথ -->` থাকে, পুরো লাইনটির
জায়গায় src/পথ ফাইলের লেখা বসে। বাইরের কোনো লাইব্রেরি লাগে না।
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / 'src'
TEMPLATE = SRC / 'index.template.html'
OUTPUT = ROOT / 'index.html'
INCLUDE = re.compile(r'^[ \t]*<!-- @include (\S+) -->\n', re.M)


def read(path):
    return path.read_text(encoding='utf-8')


def build():
    used = set()

    def insert(match):
        path = SRC / match[1]
        if not path.is_file():
            sys.exit('build: file not found: src/' + match[1])
        used.add(path)
        text = read(path)
        return text if text.endswith('\n') else text + '\n'

    html = INCLUDE.sub(insert, read(TEMPLATE))

    # নতুন টুকরো বানিয়ে include লিখতে ভুলে গেলে টুলটি চুপচাপ বাদ পড়ত
    unused = sorted(set(SRC.rglob('*.html')) - used - {TEMPLATE})
    if unused:
        sys.exit('build: not included in template: '
                 + ', '.join(p.relative_to(ROOT).as_posix() for p in unused))
    return html


if __name__ == '__main__':
    html = build()
    if '--check' in sys.argv:
        if not OUTPUT.is_file() or read(OUTPUT) != html:
            sys.exit('build: index.html does not match src/')
        print('build: index.html matches src/')
    else:
        OUTPUT.write_text(html, encoding='utf-8')
        print('build: index.html written')
