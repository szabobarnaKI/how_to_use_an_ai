# Working with AI on research code

A small website on working with AI assistants on research code, styled after a plain Quarto academic site (top bar with the author's name, one "On this page" list, short pages, plain link lists).

| Page | Content |
|---|---|
| `index.html` | Home: short introduction and links to the three sections |
| `principles.html` | The general principles (any AI, any language) |
| `stata.html` | Stata in practice: index of the topic pages, grouped under Setup, Tools, Working, Publishing |
| `stata/*.html` | One short page per topic: repository and token, `ghlog`, `ghpull`, runner and test file, `ntfy`/`alarm`, debugging round and handoffs, validation, knowledge base, publishing |
| `glossary.html` | Short explanations of the terms used |
| `ai-setup.html`, `ai-setup-prompt.md` | Standing instructions to paste into any AI assistant, with a Stata add-on |
| `feedback.html` | Feedback form (name, email, message), delivered to the author by email via Web3Forms; every page's footer links to it |

## Editing

The pages are generated from the fragments in `build/pages/` (page content only), `build/style.html` (shared styles), `build/prompt_*.txt` (the AI setup text). Edit those, then run `python3 build/build.py`; it rewrites all pages and `ai-setup-prompt.md`. Small text fixes can also be made directly in the generated HTML, but they are overwritten at the next build.

## Feedback form

The form posts to [Web3Forms](https://web3forms.com/), which emails each message to the address the access key was created for; that address never appears on the site. Free plan: 250 messages a month.

1. On web3forms.com, enter the email address that should receive the messages; the access key arrives by email.
2. Put the key in `FORM_KEY` at the top of `build/build.py` and run `python3 build/build.py` (or replace `YOUR_ACCESS_KEY_HERE` in `feedback.html` directly). The key is public by design; it only lets forms send to your address.
3. Until the key is set, the page says the form is not set up yet and the Send button is disabled.

Each email has the subject "Website feedback", the sender's name, email and message, and the page the reader came from. Replying to the email answers the reader directly.

## Test-view the site before publishing

The site is plain HTML, so it needs no server or installation.

1. **Open it locally.** Keep the folder structure (`index.html` next to the `stata/` folder) and double-click `index.html`. Without an internet connection the browser falls back to system fonts; everything else works.
2. **Click through it.** Try the top bar, the "On this page" list on the right (it follows your scrolling), the *Copy* buttons that appear when you point at a code box, the links from `stata.html` to each topic page and back.
3. **Check the phone layout.** Press `F12`, then `Ctrl+Shift+M`, and choose a phone size. The right-hand list disappears below about 1100 px, and the top bar splits into two rows below 600 px.
4. **Check dark mode.** The site follows the operating system's light/dark setting (developer tools → ⋮ → *More tools → Rendering* → *Emulate CSS prefers-color-scheme: dark*).
5. **Check printing (optional).** `Ctrl+P`; the top bar and the side list are hidden automatically.

## Publish with GitHub Pages

1. Create a **public** repository and upload everything in this folder except `build/` (keeping `build/` does no harm). GitHub Pages from a private repository requires a paid plan.
2. Repository **Settings → Pages → Build and deployment**: Source *Deploy from a branch*, branch `main`, folder `/ (root)` → Save.
3. After a minute or two the site is live at `https://<username>.github.io/<repository>/`.


Written by Barna Szabó-Söderberg. This website was created with the help of Claude AI (Opus 5.5, Anthropic).
