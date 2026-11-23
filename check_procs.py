import subprocess
try:
    out = subprocess.check_output(['wmic', 'process', 'get', 'ProcessId,CommandLine'], text=True, errors='ignore')
    for line in out.splitlines():
        if any(x in line for x in ['telegram', 'piran', '9290190703']):
            print("MATCH:", line)
except Exception as e:
    print("Error:", e)
