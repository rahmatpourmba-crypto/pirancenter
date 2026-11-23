gradlew_sh = """#!/bin/sh
exec gradle "$@"
"""
with open(r'C:\Users\Admin\Desktop\PiranCenter\android\gradlew', 'w', encoding='utf-8') as f:
    f.write(gradlew_sh)

print("Created gradlew shell script")
