#!/usr/bin/env python3
"""Register the on-demand macOS bridge for Wover. No persistent service."""
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
import host

NAME = "org.wover.chatgpt"
EXTENSION = "wover-chatgpt@local.invalid"
HERE = Path(__file__).resolve().parent


def write(path, text, mode=0o600):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        tmp.write(text.encode("utf-8"))
    os.chmod(tmp.name, mode)
    os.replace(tmp.name, path)


def register(base, remove=False):
    root = base / "Wover-ChatGPT"
    launcher = root / "start"
    script = root / "host.py"
    manifests = [
        base / browser / "NativeMessagingHosts" / (NAME + ".json") for browser in ("zen", "Mozilla")
    ]
    for path in manifests:
        if path.is_symlink() or (
            path.exists() and json.loads(path.read_text()).get("path") != str(launcher)
        ):
            raise SystemExit("Obcy plik rejestracji, przerwano: " + str(path))
    if remove:
        for path in manifests + [launcher, script]:
            path.unlink(missing_ok=True)
        return
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    write(script, (HERE / "host.py").read_text(encoding="utf-8"))
    write(
        launcher,
        "#!/bin/sh\nexport PATH=/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin\nexec "
        + shlex.quote(sys.executable)
        + " -I -B "
        + shlex.quote(str(script))
        + "\n",
        0o700,
    )
    descriptor = dict(
        name=NAME,
        description="Wover ChatGPT via Codex CLI",
        path=str(launcher),
        type="stdio",
        allowed_extensions=[EXTENSION],
    )
    for path in manifests:
        path.parent.mkdir(parents=True, exist_ok=True)
        write(path, json.dumps(descriptor, indent=2))


def main():
    os.umask(0o077)
    args = sys.argv[1:]
    if args not in ([], ["--remove"], ["--test"]):
        sys.exit("python3 install.py [--test | --remove]")
    if sys.platform != "darwin" or os.getuid() == 0:
        sys.exit("Uruchom na swoim koncie macOS bez sudo.")
    base = Path.home() / "Library/Application Support"
    if args == ["--remove"]:
        register(base, True)
        print("Usunięto połączenie z Codex. Słownik pozostaje w przeglądarce.")
        return
    try:
        cli = host.cli_path()
        host.check_login(cli)
        if args == ["--test"]:
            result = host.translate(
                dict(
                    text="The attacker tampered with the logs.",
                    source="en",
                    target="pl",
                    focus="tampered with",
                ),
                diagnostic=True,
            )
            print(json.dumps(result, indent=2, ensure_ascii=False))
            return
    except (host.Problem, subprocess.TimeoutExpired) as exc:
        if "cli" in locals():
            print("Sprawdź logowanie:", shlex.quote(cli), "login status")
        sys.exit(str(exc))
    register(base)
    print("Połączono z lokalnym Codex CLI. W Zen otwórz about:debugging#/runtime/this-firefox")
    print("Wczytaj tymczasowy dodatek, wybierając zaznaczony plik w Finderze.")
    print("Settings → Translation → Translate into: Polish → Translation service: ChatGPT (Codex CLI).")
    repo = HERE.parent.parent
    subprocess.run(["open", "-R", str(repo / "manifest.json")], check=False)


if __name__ == "__main__":
    main()
