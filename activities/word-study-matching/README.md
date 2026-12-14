# Word Study: Matching activity

Reusable template for a Wordly Wise "Word Study" section (usually D) where the student **matches each definition to one word from a short printed list**: prefix, suffix and root exercises such as 11D (*mono-* / *uni-*). Each definition gets a blank; tapping it opens a picker with every word in the list. Built from Lesson 11D.

This is not Type 11 (Word Parts, sentences + a 30-word shared bank) and not Just the Right Word (bold phrase + lesson word list). Use it only when the printed exercise is *N definitions, a bank of about N words, one word per definition*.

## Configure a new activity

Copy `template.html` (never a previous instance) to `worksheets/{child}/YYYY-MM-DD-wordly-wise-lesson-{N}d-word-study-{topic}.html` and edit **only** the JSON in the `<script type="application/json" id="activityConfig">` block:

- Add the completed worksheet to the matching Wordly Wise lesson index file and publish the matching index copy. This is required for every new lesson activity.

- `meta.lessonLabel`, `meta.title` — header text (e.g. `11D`, `Word Study: Prefixes`)
- `meta.instructions` — the directions as read aloud and shown on screen. Replace "write each word in the space provided" with "Tap the blank to choose the word". Spell prefixes without the hyphen (`mono`, `uni`) so text-to-speech does not read a dash.
- `meta.printInstructions` — the directions exactly as printed in the book (hyphens and "write" intact); used only in Export / Print
- `meta.storageKey` — **must be unique per instance**. Pattern: `ww{book}_lesson_{N}d_word_study_matching_{child}_{YYYY_MM_DD}_v1`
- `meta.backHref`, `meta.backLabel` — link back to the lesson index
- `meta.bookLabel`, `meta.wordListLabel`, `meta.printTitle` — header, word-list title, Export / Print heading
- `meta.studentName` — take it from the child's profile (Christina: `Tina #14`). It prints large, boxed, in the upper right of the Export / Print page.
- `bank` — the printed word list, in printed order, as plain strings
- `items` — array of `{ clue, answer, hint }`:
  - `clue` — the printed definition, exactly as printed (no trailing period needed)
  - `answer` — lower-case, **exactly as it appears in `bank`** (the browser console warns on load if it does not)
  - `hint` — shown only after a check marks the item wrong. It names the *concept* (what the prefix or word part means) and must never contain the answer word

If the scan has no answer key, work the answers out from the definitions and tell the user they were inferred.

## Built-in behaviour

- The word list at the top only speaks the word; it never fills a blank. Words in this kind of exercise are not on the lesson word list, so there are **no definition pop-ups** (the clues are the definitions).
- Tap a blank to open the picker: the clue with a ▶, then every word in the bank, each with its own 🔊 that speaks without selecting. A word already used in another item shows a neutral "used" marker; reuse is allowed. A "Clear this answer" button appears when an answer is set.
- Choosing a word closes the picker, returns focus to the blank, and reads the definition plus the word aloud after about 300 ms. It never reveals correctness.
- Whole-worksheet review: 3 checks, a warning (no check spent) for unanswered items, pips (gray unanswered, blue answered, green correct, red needs another look), adult code-gated extra check, autosave, double-tap Clear
- Export / Print: the name in large type in the upper right (same row as the title, wide gap), directions as printed, the word list, then each definition with the student's word in bold + underline (blank line if unanswered). No answer key.

The template ships with the Lesson 11D content as a worked example.
