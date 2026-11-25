p = r'C:\Users\Admin\Desktop\PiranCenter\worker_d1_full.js'
with open(p, 'r', encoding='utf-8') as f:
    w = f.read()

old_order = 'const dataQuery = `SELECT * FROM listings ${whereSql} ORDER BY urgent DESC, created_at DESC LIMIT ? OFFSET ?`;'
new_order = 'const dataQuery = `SELECT * FROM listings ${whereSql} ORDER BY (CASE WHEN phone = \'0914.......\' THEN 1 ELSE 0 END) ASC, urgent DESC, created_at DESC LIMIT ? OFFSET ?`;'

assert old_order in w, "old_order not found in worker_d1_full.js"
w = w.replace(old_order, new_order, 1)

with open(p, 'w', encoding='utf-8') as f:
    f.write(w)
print("Patched worker_d1_full.js to prioritize real & new ads first!")
