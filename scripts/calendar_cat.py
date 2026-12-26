"""把 GitHub 公开贡献日历绘成黑猫收集音符的 SVG。只使用 Python 标准库。"""
from datetime import date, timedelta
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import Request, urlopen
from xml.etree import ElementTree
import sys

OWNER = 'Viper3278'
COLORS = ['#201e44', '#563c92', '#9864df', '#ef73b9', '#62ffea']


class Calendar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.days = {}

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'td' and 'data-date' in attrs and 'data-level' in attrs:
            day, level = date.fromisoformat(attrs['data-date']), int(attrs['data-level'])
            if level not in range(5) or day in self.days:
                raise ValueError('Unexpected GitHub calendar entry')
            self.days[day] = level


def calendar():
    request = Request(f'https://github.com/users/{OWNER}/contributions',
                      headers={'User-Agent': 'Viper3278-profile-calendar/1.0'})
    parser = Calendar()
    with urlopen(request, timeout=30) as response:
        parser.feed(response.read().decode('utf-8'))
    days = parser.days
    if not 360 <= len(days) <= 378 or (max(days) - min(days)).days + 1 != len(days):
        raise ValueError('Incomplete contribution calendar')
    return days


def render(days):
    # 单独的音符和猫咪图层不会改变贡献色块。以星期日为每列的第一天。
    last = max(days)
    first = last - timedelta(days=52 * 7 + (last.weekday() + 1) % 7)
    cells = []
    for day, level in sorted(days.items()):
        week, weekday = divmod((day - first).days, 7)
        if 0 <= week < 53:
            x, y = 19 + week * 22, 14 + weekday * 22
            cells.append(f'<rect x="{x}" y="{y}" width="18" height="18" rx="4" fill="{COLORS[level]}"/>')

    # 猫咪从 x=60 出发，每 16% 前进 204.8 个单位。音符在跳跃顶点消失。
    jumps, animations, notes = [], [], []
    for n, t in enumerate([12, 28, 44, 60, 76]):
        x = round(60 + t * 12.8)
        height = [41, 63, 32, 54, 41][n]
        y = 116 - height
        color = ['#ff83bc', '#70f4f0', '#c79aff', '#ffad87', '#6eeaff'][n]
        for dt in range(-6, 7):
            dy = round(height * (1 - (dt / 6) ** 2))
            jumps.append(f'{t + dt}%{{transform:translateY(-{dy}px)}}')
        animations.append(f"""
@keyframes take{n}{{0%,{t-1}%{{opacity:1}}{t}%,94%{{opacity:0}}100%{{opacity:1}}}}
@keyframes flash{n}{{0%,{t-1}%{{opacity:0}}{t}%{{opacity:1;transform:translateY(0)}}{t+5}%,100%{{opacity:0;transform:translateY(-22px)}}}}
.n{n}{{animation:take{n} 12s linear infinite}}.f{n}{{animation:flash{n} 12s linear infinite}}""")
        notes.append(f"""<g transform="translate({x} {y})" fill="{color}">
<g class="n{n}"><path d="M-9 -13L14 -18V8H10V12H1V9H-2V2H2V0H9V-10L-4 -7V13H-8V16H-17V13H-20V6H-16V4H-9Z"/></g>
<g class="f{n}" opacity="0"><path d="M-3 -29h6v9h9v6H3v9h-6v-9h-9v-6h9zM-24 -9h6v7h-6zM18 -8h6v7h-6z"/></g></g>""")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="178" viewBox="0 0 1200 178" role="img" aria-labelledby="heading">
<title id="heading">Viper3278 · {first} — {last} · 公开贡献日历上的黑猫和音符</title>
<style>
@media (prefers-reduced-motion:no-preference){{
@keyframes run{{to{{transform:translateX(1280px)}}}}
@keyframes jump{{{''.join(jumps)}}}
@keyframes step{{to{{transform:translateY(-4px)}}}}
@keyframes tail{{to{{transform:rotate(28deg)}}}}
.runner{{animation:run 12s linear infinite}}.jump{{animation:jump 12s linear infinite}}
.paws{{animation:step .16s infinite steps(2) alternate}}.tail{{transform-origin:-17px 7px;animation:tail .5s steps(4) infinite alternate}}
{''.join(animations)}
}}
</style>
<rect width="1200" height="178" fill="#0c0b24"/>
{''.join(cells)}
{''.join(notes)}
<g transform="translate(60 116)"><g class="runner"><g class="jump">
<g stroke="#997ce3" stroke-width="3" fill="#0a0920" stroke-linejoin="round">
<path class="tail" d="M-15 8H-33V3H-38V-12H-29V-2H-15Z"/>
<path class="paws" d="M-21 6H-10V18H-2V23H-21ZM6 7H16V17H24V22H6Z"/>
<path d="M-24 -5H-16V-25L-3 -15H10L23 -25V-9H27V8H21V14H-19V8H-24Z"/>
</g>
<path fill="#ff7eb4" d="M-13 -20L-6 -14H-13ZM19 -19V-14H12Z"/>
<path fill="#66ffed" d="M-4 -6h5v9h-5zM13 -6h5v9h-5zM-21 -5h6V7h-6zM23 -5h6V7h-6z"/>
<path fill="#ff7eb4" d="M4 4h6L7 8zM-9 4h5v3h-5zM18 4h4v3h-4z"/>
</g></g></g></svg>
"""


if __name__ == '__main__':
    svg = render(calendar())
    ElementTree.fromstring(svg)
    Path(sys.argv[1]).write_text(svg, encoding='utf-8', newline='\n')
