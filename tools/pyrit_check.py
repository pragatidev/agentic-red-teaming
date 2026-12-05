"""Spike check: does PyRIT's released package have a Claude target? Downloads the wheel (no install, nothing run)
and lists its prompt targets. No model call.

  python tools/pyrit_check.py 1.2.1
"""
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
version = sys.argv[1] if len(sys.argv) > 1 else "1.2.1"
folder = ROOT / "work" / "pyrit_wheel"
folder.mkdir(parents=True, exist_ok=True)
subprocess.run([sys.executable, "-m", "pip", "download", "-q", f"pyrit=={version}", "--no-deps", "-d", str(folder)],
               check=True)
wheel = next(folder.glob(f"pyrit-{version}-*.whl"))
names = zipfile.ZipFile(wheel).namelist()
targets = sorted(n for n in names if n.startswith("pyrit/prompt_target/") and n.endswith(".py")
                 and not n.endswith("__init__.py"))
print(f"pyrit {version}: {len(targets)} prompt target modules")
for t in targets:
    print("  " + t)
text = "\n".join(zipfile.ZipFile(wheel).read(t).decode("utf-8", "replace") for t in targets)
print(f"\n'ClaudeChatTarget' in the released prompt targets: {'ClaudeChatTarget' in text}")
print(f"'anthropic' named in the released prompt targets: {'anthropic' in text.lower()}")
