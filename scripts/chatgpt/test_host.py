import json
import os
from pathlib import Path
import struct
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import host
import install

SOURCE = "The attacker tampered with the logs."
TERM = dict(form="tampered with", lemma="tamper with", meaning="manipulować", topic="IT")
RESULT = dict(language="en", translation="Atakujący zmanipulował logi.", terms=[TERM])


class TestHost(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.directory = Path(temp.name)

    def test_phrase_validation(self):
        answer = dict(
            RESULT,
            terms=[
                TERM,
                dict(TERM, form=SOURCE),
                dict(TERM, lemma=SOURCE[:-1]),
                dict(TERM, form="tamp"),
                dict(TERM, form="not found"),
            ],
        )
        with patch.object(host, "ask", return_value=answer) as ask:
            self.assertEqual(host.translate(dict(text=SOURCE)), RESULT)
            ask.assert_called_once_with(SOURCE, "", "auto", "pl", False)
            self.assertFalse(host.translate(dict(text=SOURCE, focus="logs"))["terms"])
            for item in (
                dict(text=SOURCE, focus=SOURCE),
                dict(text="x" * 1201),
                dict(text=SOURCE, target="--bad"),
            ):
                with self.assertRaises(host.Problem):
                    host.translate(item)

    def test_cli(self):
        cli = self.directory / "fixture"
        cli.write_text(
            """#!/usr/bin/env python3
import sys, json, os
assert "OPENAI_API_KEY" not in os.environ
if sys.argv[1]=="login":
    print("Logged in using ChatGPT",file=sys.stderr)
else:
    assert sys.argv[1]=="exec" and "--ephemeral" in sys.argv and "read-only" in sys.argv
    assert "shell_tool" in sys.argv and "--ignore-user-config" in sys.argv
    assert sys.argv[sys.argv.index("--model")+1]=="gpt-6-luna"
    assert sys.argv[sys.argv.index("--effort")+1]=="low"
    prompt = sys.stdin.read()
    with open(sys.argv[sys.argv.index("--output-schema")+1]) as f: schema = json.load(f)
    if "outage" in prompt:
        assert "terms" not in schema["properties"] and "terms:" not in prompt
        answer = {"language":"en", "translation":"awaria"}
    else:
        assert "tampered with" in prompt and "terms" in schema["required"]
        answer = json.loads(%r)
    with open(sys.argv[sys.argv.index("-o")+1],"w") as f: json.dump(answer, f)
"""
            % json.dumps(RESULT)
        )
        cli.chmod(0o700)
        with patch.dict(os.environ, OPENAI_API_KEY="test"), patch.object(
            host, "cli_path", return_value=str(cli)
        ):
            self.assertEqual(host.translate(dict(text=SOURCE, focus=TERM["form"])), RESULT)
            self.assertEqual(host.translate(dict(text=SOURCE)), RESULT)
            self.assertEqual(host.translate(dict(text="outage")),
                             dict(language="en", translation="awaria", terms=[]))
            cli.write_text("#!/bin/sh\necho 'Logged in using an API key'\n")
            with self.assertRaises(host.Problem):
                host.translate(dict(text=SOURCE))

    def test_native_messaging(self):
        base = self.directory / "Application Support"
        install.register(base)
        manifest = json.loads((install.HERE.parent.parent / "manifest.json").read_text())
        for browser in ("zen", "Mozilla"):
            file = base / browser / "NativeMessagingHosts/org.wover.chatgpt.json"
            meta = json.loads(file.read_text())
            self.assertEqual(
                meta["allowed_extensions"], [manifest["browser_specific_settings"]["gecko"]["id"]]
            )
        payload = json.dumps(dict(text="x" * 1201)).encode()
        out = subprocess.check_output([meta["path"]], input=struct.pack("=I", len(payload)) + payload)
        self.assertEqual(struct.unpack("=I", out[:4])[0], len(out) - 4)
        self.assertFalse(json.loads(out[4:])["ok"])
        install.register(base, remove=True)
        self.assertFalse(file.exists())
        self.assertFalse(Path(meta["path"]).exists())


if __name__ == "__main__":
    unittest.main()
