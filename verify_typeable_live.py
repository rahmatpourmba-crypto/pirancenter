import urllib.request, urllib.error, json

h = urllib.request.urlopen(urllib.request.Request(
    'https://pirancenter.shahramsade87.workers.dev',
    headers={'User-Agent': 'Mozilla/5.0'}
)).read().decode('utf-8')
print('Has piranCategoryList:', 'piranCategoryList' in h)
print('Has piranLocationList:', 'piranLocationList' in h)
print('Has کهنه‌لاهیجان:', 'کهنه‌لاهیجان' in h)

req = urllib.request.Request(
    'https://pirancenter.shahramsade87.workers.dev/api/listings',
    data=json.dumps({'title': 'تست', 'neighborhood': 'تهران سعادت آباد'}).encode('utf-8'),
    headers={'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0'},
    method='POST'
)
try:
    urllib.request.urlopen(req)
    print("Block test: FAILED")
except urllib.error.HTTPError as e:
    body = json.loads(e.read().decode('utf-8'))
    print("Block test status:", e.code, "success:", body['success'], "error:", body['error'])
