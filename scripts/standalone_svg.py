"""Convert the chat-widget SVG diagrams into standalone SVGs (own colours, white card) for GitHub."""
import re, sys, pathlib
STYLE = """<style>
text{font-family:Inter,Segoe UI,Helvetica,Arial,sans-serif}
.th{font-size:14px;font-weight:600;fill:#2C2C2A}.ts{font-size:12px;fill:#444441}.t{font-size:14px;fill:#2C2C2A}
.leader{stroke:#888780;stroke-width:0.8;stroke-dasharray:3 3;fill:none}
.c-blue{fill:#E6F1FB;stroke:#185FA5}.c-teal{fill:#5DCAA5;stroke:#0F6E56}.c-gray{fill:#B4B2A9;stroke:#5F5E5A}
.c-coral{fill:#F0997B;stroke:#993C1D}.c-purple{fill:#CECBF6;stroke:#534AB7}
</style>"""
src, dst = map(pathlib.Path, sys.argv[1:3])
s = src.read_text()
m = re.search(r'viewBox="0 0 (\d+) (\d+)"', s); w, h = m.groups()
s = s.replace('width="100%"', f'width="{w}" height="{h}" xmlns="http://www.w3.org/2000/svg"', 1)
s = re.sub(r'(<svg[^>]*>)', r'\1' + STYLE + f'<rect x="0" y="0" width="{w}" height="{h}" fill="#ffffff"/>', s, count=1)
s = s.replace('var(--t)', '#5F5E5A')
dst.write_text(s); print(dst, len(s))
