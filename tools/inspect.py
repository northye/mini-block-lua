# -*- coding: utf-8 -*-
import re
t = open('docs/global.html', encoding='utf-8').read()
# find content h2 with id
m = re.search(r'<h2 id="[^"]*"', t)
print(m.group(0) if m else "none")
i = t.find('<h2 id=')
print(t[i:i+1400])
