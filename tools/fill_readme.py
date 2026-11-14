"""Write a program's README from a template, inserting the real output of its Qiskit version.

Usage (from the repo root):  python tools/fill_readme.py <template.md> <program_folder>
The template must contain a line with just OUTPUT inside a code block.
"""
import subprocess
import sys
from pathlib import Path

template, folder = Path(sys.argv[1]), Path(sys.argv[2])
text = template.read_text(encoding="utf-8")               # read FIRST...
out = subprocess.run([sys.executable, str(folder / "qiskit_impl.py")],
                     capture_output=True, text=True, check=True).stdout.rstrip()
(folder / "README.md").write_text(text.replace("\nOUTPUT\n", "\n" + out + "\n"), encoding="utf-8")  # ...then write
print(f"Wrote {folder / 'README.md'}")
