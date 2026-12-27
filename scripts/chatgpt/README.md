# Wover + ChatGPT on macOS

Use ChatGPT to translate a selection and save individual words or phrases to Wover.
The local helper runs Codex CLI with `gpt-6-luna` and low reasoning effort. Single-word
lookups request just the language and a short translation. For sentences, Wover also
requests a list of useful terms. These settings apply only to Wover.

## Requirements

- Zen or Firefox 142 or later on macOS
- Python 3.9 or later
- A recent Codex CLI signed in with ChatGPT, with access to `gpt-6-luna`

The helper checks the CLI bundled with ChatGPT in Applications first, then looks
for a standalone installation. Requests count toward your ChatGPT usage limits.
The helper rejects API-key sign-ins.

## Install or update the helper

Run these commands from the repository root as your regular macOS user, without sudo.

```sh
python3 scripts/chatgpt/install.py --test
python3 scripts/chatgpt/install.py
```

The optional test sends “The attacker tampered with the logs.” to Codex. Look for a
Polish translation and the dictionary form “tamper with” in the JSON response.
You can choose any supported target language in the extension.

The installer copies the helper to `~/Library/Application Support/Wover-ChatGPT`
and registers it in the Zen and Mozilla `NativeMessagingHosts` directories.
The browser starts it on demand. It communicates over standard input and output
without opening a network port.

**Already using Wover?** When only the helper changes, rerun the installer.
The next uncached lookup uses the updated helper. You can leave the extension loaded.

## Load the extension

1. Disable the original Wover extension to avoid duplicate popups. This fork has
   separate storage. Use Wover’s JSON backup and restore to move your vocabulary.
2. Open `about:debugging#/runtime/this-firefox`, click **Load Temporary Add-on**
   and select the `manifest.json` file highlighted in Finder. You can also load
   an unsigned XPI from `dist/` if you built one.
3. In **Settings → Translation**, set **Translate into** to your preferred language.
   Choose **ChatGPT (Codex CLI)** under **Translation service**.
4. Reload any article you had open before loading the extension.

Temporary add-ons must be loaded again after a browser restart. Back up your words
before removing the extension. Internal browser pages and the built-in PDF viewer
do not support Wover’s content script.

## Translate a sentence and save a term

Select a sentence of up to 1,200 characters, point at the selection and hold **Ctrl**.
You can also hold **Ctrl** over a word and click **Translate the whole sentence**.

For example, select “The attacker tampered with the logs.” Click ☆ beside
**tamper with** to save that phrase. The sentence and its translation appear
as an example. Click an omitted word in the original text to ask about it in context.
To save a multiword expression, select a longer sentence containing it.

Wover keeps the first example and up to 30 additional distinct examples per term.
Adding an example preserves your review schedule.

## Usage and privacy

With ChatGPT selected, word lookups, sentence translations and retranslations of saved
words use Codex. Moving the pointer while holding Ctrl can trigger more requests.
For more control, turn off hold-to-lookup and choose a shortcut in **Looking up words**.

The helper sends text and language codes to Codex. Clicking an omitted word sends
the sentence again with the selected word as the focus. Page titles and URLs remain
in local examples. The existing definition and word-form services may still receive
individual words. Avoid translating confidential text.

## Troubleshooting and removal

If Wover cannot reach the helper, run the installer again under the same macOS account
as your browser. If a translation fails, run the test above and check the sign-in
status of the CLI identified by the installer. Update the CLI if it reports an unknown option.

To unregister the helper and keep your vocabulary in the browser, run

```sh
python3 scripts/chatgpt/install.py --remove
```

## Development checks

The interface test requires Node.js and the `jsdom` module. These checks use
simulated responses and do not contact your ChatGPT account.

```sh
python3 -B scripts/chatgpt/test_host.py
node scripts/chatgpt/test_extension.cjs
bash scripts/build.sh
```
