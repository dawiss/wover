<p align="center">
  <img src="icons/icon.svg" width="96" height="96" alt="Wover logo">
</p>

<h1 align="center">Wover + ChatGPT</h1>

<p align="center">
  <b>Hold a key, point at a word, learn it.</b><br>
  A Firefox extension for learning vocabulary while you read.
</p>

<p align="center">
  <img alt="Firefox 142+" src="https://img.shields.io/badge/Firefox-142%2B-FF7139?logo=firefoxbrowser&logoColor=white">
  <img alt="Manifest V3" src="https://img.shields.io/badge/Manifest-V3-555555">
  <img alt="Status: prototype" src="https://img.shields.io/badge/status-prototype-orange">
</p>

<p align="center">
  <img src="docs/screenshots/popup.png" width="760" alt="The Wover popup over an article, showing a word's pronunciation, translation and definitions. Saved words in the article are highlighted.">
</p>

## ChatGPT via Codex CLI (macOS, Zen and Firefox)

This fork of [AEA1212/wover](https://github.com/AEA1212/wover) adds an optional translation service.
[Setup and troubleshooting guide](scripts/chatgpt/README.md).

1. Use Python 3.9+ and a recent Codex CLI signed in **with ChatGPT**. Run
   `python3 scripts/chatgpt/install.py` from this repository without sudo.
2. Load this fork's manifest as a temporary extension (instructions below).
3. Choose **Settings → Translation → Translate into** and **Translation service → ChatGPT (Codex CLI)**.
4. Select a sentence (up to 1,200 characters), place the pointer over it and hold Ctrl.
   Click ☆ beside a term to save its dictionary form, meaning and example.
   Click an omitted word to ask about it in context. For a phrase, select the surrounding sentence.
   Saved terms use the existing Wover lists and review schedule. The first example and up to 30 additional
   distinct examples are retained for each term.

The original providers remain available. This fork has its own add-on ID and storage.
Disable the upstream extension when trying it to avoid duplicate popups. Use Wover's JSON backup
and restore to move your vocabulary between copies. Export a backup before removing a temporary add-on.

## ✨ Features

- 🔍 Hold <kbd>Ctrl</kbd> and point at a word to see its definition, pronunciation and translation (or press a key twice, or use your own shortcut)
- ➕ Save words with one click, together with the sentence you found them in
- 🖍️ Saved words are highlighted on every page, more strongly the less you know them
- 🔊 Pick the accent you hear for each language, like British English, Austrian German or Brazilian Portuguese
- 🔤 Knows every form of your words: after you save *run*, *ran* and *running* are highlighted too, as are *ging* and *gegangen* after *gehen*, in every language Wiktionary covers. Related words count too: save *happy* and *happiness*, *unhappy* and *happily* light up. Each word's forms are under **Forms** in your list
- 🧠 Review them with spaced-repetition flashcards, and have the review open when Firefox starts or after the days and hours you choose
- 🌍 Keep a separate list for each language
- 🎨 Pick a colour scheme and a light, dark or system theme
- 💾 Back up, restore and export your words
- 🔒 Your words stay in your browser

## 📸 Gallery

| Review | Word lists |
| --- | --- |
| <img src="docs/screenshots/review.png" alt="A flashcard with its translation, definitions, rating buttons and review stats."> | <img src="docs/screenshots/words.png" alt="The word list with English and German lists."> |

| Colour schemes | Dark mode |
| --- | --- |
| <img src="docs/screenshots/colors.png" alt="Highlighting settings with colour schemes and highlight levels."> | <img src="docs/screenshots/popup-dark.png" alt="The popup in dark mode."> |

## 📦 Installation

### Firefox Add-ons (upstream version without this integration)

<a href="https://addons.mozilla.org/en-US/firefox/addon/wover/"><img alt="Get Wover on Firefox Add-ons" src="https://img.shields.io/badge/Firefox_Add--ons-Get_Wover-FF7139?logo=firefoxbrowser&logoColor=white&style=for-the-badge"></a>

### From source

1. Download this repository (**Code → Download ZIP**, then unzip it).
2. In Firefox, open `about:debugging#/runtime/this-firefox`.
3. Click **Load Temporary Add-on…** and choose `manifest.json`.

⚠️ Firefox removes temporary add-ons when it restarts, so repeat step 3 after each restart.

## 🚀 How to use

1. Choose the language you want translations in (the settings open when you install Wover).
2. On any web page, hold <kbd>Ctrl</kbd> and point at a word. You can change the key, or press it twice, or set your own shortcut in **Settings → Looking up words**.
3. Click **+ Add to my … words**.
4. Click the Wover button in the toolbar to review your words.

⚠️ Wover can't run on Firefox's own pages, in Reader View or in the PDF viewer.

## 🔒 Privacy

Saved entries and settings are kept in browser storage. Standard word lookups can contact
Wiktionary and Free Dictionary API. Wover fetches word forms from kaikki.org. The standard providers
use Google Translate or MyMemory. Selecting ChatGPT sends translation text through the local native
helper to Codex under your account, including when you retranslate saved words. This consumes plan
usage. The helper does not forward page URLs, titles or the vocabulary database. Sentence mode
does not send the selection to the standard providers. Clicking an omitted word sends the text
again with that word as focus. The on-demand helper accepts only this fork's ID and uses no API key.
The helper writes no vocabulary database. Codex and your provider's data policies still apply.
