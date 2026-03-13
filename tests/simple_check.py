
print("Hello, let's check the project")

import os
print("Current directory:", os.getcwd())
print("Files in current dir:", os.listdir('.'))

print("\nChecking src directory...")
if os.path.exists('src'):
    print("src exists, files:", os.listdir('src'))
else:
    print("src does not exist")
