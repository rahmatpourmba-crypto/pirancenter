import json

with open(r'C:\Users\Admin\.gemini\antigravity\brain\cbf985c5-0073-4635-9c13-b65f4cadaaf5\.system_generated\logs\transcript_full.jsonl', 'r', encoding='utf-8') as f:
    for line in f:
        if '"step_index":1892' in line:
            obj = json.loads(line)
            tc = obj['tool_calls'][0]
            print("Tool name:", tc.get('name'))
            print("Args keys:", list(tc['args'].keys()))
            args = tc['args'].get('Arguments', {})
            print("Arguments type:", type(args))
            if isinstance(args, dict):
                code = args.get('code', '')
                print("Code length:", len(code))
                with open(r'C:\Users\Admin\Desktop\PiranCenter\step_1892_code.js', 'w', encoding='utf-8') as cf:
                    cf.write(code)
                print("Saved step_1892_code.js!")
