with open('frontend/index.html', 'r', encoding='utf-8') as f:
    content = f.read()
print('Total length:', len(content))
print('Has </html>:', '</html>' in content)
print('Has </body>:', '</body>' in content)
print('Has scripts:', '<script src=' in content)

import re
panels = re.findall(r'id="view-(\w+)"', content)
print('View panels:', panels)

navs = re.findall(r'data-view="(\w+)"', content)
print('Nav items:', navs)

# Check settings view content
idx = content.find('view-settings')
print('Settings section snippet:', repr(content[idx:idx+200]))

# Check end of file
print('Last 300 chars:', repr(content[-300:]))
