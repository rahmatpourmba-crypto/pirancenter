import urllib.request
import sys

sys.stdout.reconfigure(encoding='utf-8')

req = urllib.request.Request(
    'https://pirancenter.shahramsade87.workers.dev',
    headers={'User-Agent': 'Mozilla/5.0'}
)

with urllib.request.urlopen(req) as response:
    raw = response.read()
    html = raw.decode('utf-8')
    print("Status:", response.status)
    print("HTML Length:", len(html))
    print("Contains 'پیران سنتر':", "پیران سنتر" in html)
    print("First 200 chars:\n", html[:200])
