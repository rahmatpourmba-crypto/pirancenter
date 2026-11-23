with open(r'C:\Users\Admin\Desktop\PiranCenter\execute_call.js', 'r', encoding='utf-8') as f:
    text = f.read()

chunk_size = 5000
chunks = [text[i:i+chunk_size] for i in range(0, len(text), chunk_size)]
print("Total chunks:", len(chunks))
for i, c in enumerate(chunks):
    fn = f'C:/Users/Admin/Desktop/PiranCenter/chunk_{i}.txt'
    with open(fn, 'w', encoding='utf-8') as out:
        out.write(c)
    print(f"Chunk {i} written, len: {len(c)}")
