# Using Words in Context activity

A reusable activity template for Wordly Wise-style sentence judgments: the student marks each sentence **C** (word used correctly) or **I** (used incorrectly).

## Configure a new activity

Copy `template.html` (never a previous instance) to `worksheets/{child}/YYYY-MM-DD-{subject}.html` and edit only the JSON in the `activityConfig` block. The template ships with a one-word sample; replace all of it.

- Add the completed worksheet to the matching Wordly Wise lesson index file and publish the matching index copy. This is required for every new lesson activity.

- `meta.title`, `meta.bookLabel`, `meta.lessonLabel`, `meta.subtitle` — page header
- `meta.instructions` — printed directions; read aloud when tapped
- `meta.wordListLabel` — title on the word bank (e.g. `Word List 10`); defaults to `Word List`
- `meta.storageKey` — **must be unique per activity instance** (progress is saved under this key)
- `meta.speechRate`, `meta.speechPitch`, `meta.maxChecks` — defaults 0.88, 1.05, 3
- `meta.studentName` — printed as the `Name:` line (e.g. `Tina #14`); leave empty for no name line
- `meta.backHref`, `meta.backLabel` — link back to the lesson index; hidden when `backHref` is empty
- `words` — the full lesson word list, one object per word: `word` and `senses` with `form`, `pos` (`n`/`v`/`adj`/`adv`), `num`, `definition`, `example`. Same shape as the Making Connections and Determining Meanings templates.
- `questions` — one object per numbered question: `word` (must match an entry in `words`) and `sentences`
- `sentences[].text` — plain text only (no HTML or markdown); it is what text-to-speech reads
- `sentences[].target` — the word to show in bold, spelled as it appears in `text` (e.g. `briefed`). The first whole-word match is bolded, ignoring case
- `sentences[].correctUse` — `true` when the word is used correctly, `false` when it is not
- `sentences[].hint` — a short concept-based explanation shown when a check finds the answer needs another look

The file must be valid JSON (no comments or trailing commas). Content mistakes (a missing word-list entry, a target that is not in its sentence, a non-boolean `correctUse`) are reported in the browser console.

## What the page does

- Word bank pinned at the top; tapping a word or a question's headword opens its definitions and examples, each with a read-aloud button.
- Tapping a sentence reads it; ▶ beside the headword reads all of that question's sentences.
- Selecting **C** or **I** reads the sentence back.
- Progress is saved in the browser.

## Checking, pips, and adult unlock

- One progress pip per question: gray = not started or incomplete, blue = answered but unchecked (or changed since the last check), green = all sentences checked and correct, red = checked with at least one incorrect. Each pip has a text label for screen readers and hover.
- `meta.maxChecks` checks are allowed. After that, answers stay editable but checking is disabled until an adult uses the **🔒 Adult: add one check** button and enters the code. Each correct code grants exactly one more check; the used-check count is never reset.
- Checking with unanswered sentences shows a **Keep working / Check anyway** warning that lists them; the warning alone never spends a check.
- **Clear all responses** uses double-tap confirmation and also clears any adult-granted checks.

## Printing

**Export / Print** produces the header, name line, directions, and each numbered question with its sentences and the selected **C** or **I** in bold and underline (`____` if unanswered). The word bank, controls, pips, hints, check results, and back link are left off.
