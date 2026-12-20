import subprocess
import os

os.chdir(r'C:\Users\Admin\Workspaces\FinnacleDesk')
os.environ['MODEL_MODE'] = 'replay'

with open('evals_output.txt', 'w') as f:
    result = subprocess.run(
        ['uv', 'run', 'pytest', 'evals', '-v'],
        capture_output=True,
        text=True
    )
    f.write("=== STDOUT ===\n")
    f.write(result.stdout)
    f.write("\n\n=== STDERR ===\n")
    f.write(result.stderr)
    f.write(f"\n\n=== EXIT CODE: {result.returncode} ===\n")

print(f"Output written to evals_output.txt with exit code {result.returncode}")
