# Activity Types

Activities are different from worksheets. A worksheet's interaction model varies by type — the container is rebuilt each time from a type pattern. An activity has a **fixed, reusable container** that ships as a template. Only the content changes (passage, error data, corrected sentences, comprehension questions). The engine, CSS, and all interaction logic are identical across every instance of the same activity type.

For worksheet taxonomy behavior (including the rule that printed Part A / Part B / Part C sections map to separate worksheet types), follow `framework/WORKSHEET_TYPES.md` and `framework/BUILD_CONSTRAINTS.md`. This file defines activity templates only.

Activity 1 (Proofreading + Comprehension) is archived in `framework/ARCHIVED_ACTIVITY_TYPES.md`.

**Non-negotiable output rule:** Save every completed activity instance to `worksheets/{child}/`. Never save output to `activities/{type}/{child}/` or `activities/proofreading/{child}/`. The `activities/` folder contains reusable templates and engines only.

---

## Wordly Wise activities (Activities 2–10)

Activities 2–10 share one pattern: a Wordly Wise lesson section (8A, 8B, 8C, …) delivered as a **template-driven activity** instead of a rebuilt worksheet. Each has `template.html` plus a `README.md` in `activities/{type}/`. The common rules are:

- Copy `template.html` as-is — never a prior instance — and edit **only the JSON in the `<script type="application/json" id="activityConfig">` block**. Do not change HTML, CSS, or JS.
- `meta.storageKey` must be unique per instance (progress autosaves under it). Pattern: `ww{book}_lesson_{N}{letter}_{type}_{child}_{YYYY_MM_DD}_v1`.
- Save to `worksheets/{child}/YYYY-MM-DD-wordly-wise-lesson-{N}{letter}-{type}.html`. Never save the completed instance under `activities/{type}/{child}/`.
- Add the new worksheet to the matching lesson index file (for example, `worksheets/{child}/YYYY-MM-DD-wordly-wise-lesson-{N}-index.html`) and update the matching published copy. Every newly created Wordly Wise worksheet must appear in its lesson index.
- Correct answers live in the config JSON, never in markup.
- Source content comes from the scanned worksheet. If the scan does not show the answer key, work answers out from the word meanings and flag the ambiguous items to the user.
- **Vocabulary comes from `resources/vocab/`, not from the scan.** The first part built for a lesson creates `resources/vocab/{series}/lesson-NN.json`; every later part copies `words` (and `formPairs`) from it instead of re-reading the word list. See `resources/README.md`.
- **Review words.** If an exercise uses a word from an *earlier* lesson (a Making Connections option, a stem word, etc.), look it up in `resources/vocab/` and put it in `reviewWords[]` — same shape as `words[]` plus `"review": true`, `"fromLesson": N`, `"forms": [...]`. It gets tap-for-definition (pop-up headed "review word, Lesson N") but is **not** added to the word bank. Never invent a definition for a word that is not in the lesson list or in `resources/`; leave it undefined and flag it. Supported by Activities 3, 4, 5, 7 and 9 (Making Connections, Determining Meanings, Completing Sentences, Finding Meanings, Applying Meanings). Activities 2 and 8 only ever show the lesson's own words, so they ignore it.

Use the activity template when the worksheet section matches one of the types below; fall back to a worksheet build (see `WORKSHEET_TYPES.md`) only if it does not.

### Activity 2: Using Words in Context

**Template:** `activities/using-words-in-context/template.html` (see its `README.md`)

Shape: sentences that either use a vocabulary word correctly or incorrectly. The student taps **C** (correct) or **I** (incorrect).

Config:
- `meta` — `title`, `bookLabel`, `lessonLabel`, `subtitle`, `instructions`, `wordListLabel`, `storageKey`, `speechRate`, `speechPitch`, `maxChecks`, `studentName`, `backHref`, `backLabel`
- `words[]` — the full lesson word list: `word` + `senses[]` (`form`, `pos`, `num`, `definition`, `example`), same shape as Activity 3
- `questions[]` — `{ word, sentences[] }`; `word` must match an entry in `words`
- `sentences[]` — `text` (plain, no markup), `target` (word shown in bold, as spelled in `text`), `correctUse` (true/false), `hint` (short concept-based explanation shown after checking)

Print: header, name line, directions, then each numbered question with the selected C or I in bold + underline (`____` if unanswered); no word bank, hints, or check results.

Behaviour: pinned word bank and headwords open tap-for-definition pop-ups; tapping a sentence reads it; ▶ reads all of a question's sentences; choosing C/I reads the sentence back; compact C/I controls beside each sentence (below it on narrow screens); one progress pip per question; checks limited by `maxChecks` with adult unlock.

Reference instance: built from Lesson 10A (`worksheets/christina/2026-11-30-wordly-wise-lesson-10a-using-words-in-context.html`).

### Activity 3: Making Connections

**Template:** `activities/making-connections/template.html` (see its `README.md`)

Shape: each prompt is a phrase with a key word or phrase; the student picks which of four vocabulary words/choices connect to it. One or more choices may be correct.

Config:
- `meta` — `lessonLabel`, `title`, `instructions`, `storageKey`, `backHref`, `backLabel`, `bookLabel`, `printTitle`, `studentName`
- `meta.wordListLabel` — title on the word bank (e.g. `Word List 10`); defaults to `Word List`
- `words[]` — `word` + `senses[]` (`form`, `pos` of `n`/`v`/`adj`/`adv`, `num`, `definition`, `example`); powers tap-for-definition
- `formPairs` — optional map of word → inflected forms that should be tappable (defaults to the word itself)
- `questions[]` — `[prompt, [4 choices], "answer letters", hint]`. Wrap the key phrase in `<em>…</em>`: it is displayed but never read aloud. Answer letters are `a`–`d`, e.g. `"bc"`.

Reference instance: built from Lesson 8B (`worksheets/christina/2026-11-10-wordly-wise-lesson-8b-making-connections.html`).

Note: the template's README says to save to `worksheets/{child}/`, which is the required output location.

### Activity 4: Determining Meanings

**Template:** `activities/determining-meanings/template.html` (see its `README.md`)

Shape: each item gives a sentence stem (containing the vocabulary word) and four endings; one or more endings correctly complete the stem. The student selects every ending that works.

Config: same `meta` / `words` / `formPairs` structure as Making Connections, plus:
- `questions[]` — `[stem, [4 endings], "answer letters", hint]`. The stem is read together with each ending when an ending is tapped or selected, so write the stem so it flows into every ending. Answer letters are `a`–`d`, e.g. `"ad"`.
- `formPairs` should list every inflected form that appears in a stem (e.g. `convenient` → `convenience`; `captive` → `captivity`; `ecstasy` → `ecstatically`), since the printed stem often uses a different form than the word bank.

Include every word in the lesson's word bank in `words`, not just those in the questions.

Reference instance: `activities/determining-meanings/christina/2026-11-11-wordly-wise-lesson-8c-determining-meanings.html`.

### Activity 5: Completing Sentences

**Template:** `activities/completing-sentences/template.html` (see its `README.md`)

Shape: each item is a sentence stem containing a vocabulary word (e.g. "A food that has fiber is"). The student finishes the sentence in their own words by typing or dictating. Open-response — there is no answer key and no checking.

Config:
- `meta` — `lessonLabel`, `title`, `instructions`, `wordListLabel`, `storageKey`, `backHref`, `backLabel`, `bookLabel`, `printTitle`, `studentName`
- `words[]` — `word` + `senses[]` (`form`, `pos` of `n`/`v`/`adj`/`adv`, `num`, `definition`, `example`); powers tap-for-definition. Include every word in the lesson's word bank.
- `formPairs` — optional map of word → inflected forms that should be tappable in stems
- `questions[]` — array of stem strings, exactly as printed

Behaviour: tap a vocabulary word for its definition; tap a stem or ▶ to hear it; one textarea per stem with **🎤 Dictate** speech-to-text (continuous, auto-restarts when the browser ends a session, ignores silence, appends finished phrases, stops text-to-speech and the tab-hidden event, reports a blocked microphone, disabled where unsupported); **▶ Read my answer** reads stem + ending; progress pips; autosave; double-tap Clear; Export / Print. No checks, no scoring — an adult reviews meaning.

Reference instance: `worksheets/christina/archive/2026-11-11-wordly-wise-lesson-8d-completing-sentences.html`.

### Activity 6: Vocabulary in Context

**Template:** `activities/vocabulary-in-context/template.html` (see its `README.md`)

Shape: the "E" section of a Wordly Wise lesson. A reading passage sits beside a list of comprehension questions; the student answers each with a complete sentence by typing or dictating. Questions that do not already contain a lesson word get a "use one lesson word" menu (each word usable once; words that appear in any question are not offered). Open-response — there is no answer key and no checking.

Config:
- `meta` — `lessonLabel`, `title`, `passageTitle`, `instructions`, `wordListLabel`, `storageKey`, `backHref`, `backLabel`, `bookLabel`, `printTitle`, `studentName`
- `words[]` — `word` + `senses[]` (`form`, `pos` of `n`/`v`/`adj`/`adv`, `num`, `definition`, `example`); powers tap-for-definition and the word menus. Include every word in the lesson's word bank.
- `formPairs` — word → every inflected form that appears in the passage or questions and should be tappable (e.g. `originate` → `origin`, `originated`)
- `passage[]` — paragraphs, each an array of sentence strings exactly as printed (the sentence is the tap-to-hear unit)
- `questions[]` — question strings, exactly as printed

Behaviour: passage and questions side by side on wide screens (stacked on narrow); tap a sentence, ▶ paragraph, question, or the directions to hear it; tap a highlighted vocabulary word for its definition; per-question textarea with **🎙️ Dictate** (same continuous, auto-restarting speech-to-text as Completing Sentences) and **▶ Read my answer**; progress pips; autosave; double-tap Clear; Export / Print. No checks, no scoring — an adult reviews meaning.

Output path: `worksheets/{child}/YYYY-MM-DD-wordly-wise-lesson-{N}e-vocabulary-in-context.html`.

Reference instance: none yet; the template ships with Lesson 7E content (from `worksheets/christina/archive/2026-11-02-wordly-wise-lesson-7e-vocabulary-in-context.html`).

### Activity 7: Finding Meanings

**Template:** `activities/finding-meanings/template.html` (see its `README.md`)

Shape: the "A" section of a Wordly Wise lesson. Each item offers four phrases; the student picks the **two** that join into a sentence correctly using a lesson word.

Config:
- `meta` — `lessonLabel`, `title`, `instructions`, `wordListLabel`, `storageKey`, `backHref`, `backLabel`, `bookLabel`, `printTitle`, `studentName`
- `words[]` — `word` + `senses[]` (`form`, `pos` of `n`/`v`/`adj`, `num`, `definition`, `example`); powers the word bank and tap-for-definition. Include every word in the lesson's word bank.
- `formPairs` — word → inflected forms that should be tappable
- `questions[]` — `[[4 phrases in printed order], "two answer letters", hint]`, e.g. `"ba"` (order irrelevant)

Behaviour: pick exactly two phrases; the assembled sentence previews and is read aloud; 3 checks, progress pips, adult-unlockable extra check, autosave, double-tap Clear, Export / Print (shared behaviour below).

Output path: `worksheets/{child}/YYYY-MM-DD-wordly-wise-lesson-{N}a-finding-meanings.html`.

Reference instance: none yet; the template ships with Lesson 7A content (from `worksheets/christina/archive/2026-11-02-wordly-wise-lesson-7a-finding-meanings.html`).

### Activity 8: Just the Right Word

**Template:** `activities/just-the-right-word/template.html` (see its `README.md`)

Shape: the "B" section of a Wordly Wise lesson. Each sentence contains a bold phrase; the student replaces it with a single lesson word (or a form of one) chosen from a drop-down menu.

Config:
- `meta` — `lessonLabel`, `title`, `instructions`, `wordListLabel`, `storageKey`, `backHref`, `backLabel`, `bookLabel`, `printTitle`, `studentName`
- `words[]` — `word` + `senses[]` (`form`, `pos` of `n`/`v`/`adj`/`adv`, `num`, `definition`, `example`); powers the word bank and tap-for-definition. Include every word in the lesson's word bank.
- `formPairs` — word → inflected forms that should be tappable
- `answerOptions[]` — the drop-down menu as `[form, pos, family]` rows: every sense form of every lesson word, **plus** each inflected form an answer needs (`exhausted`, `originated`, `punctuated`, …). Same menu for every question.
- `questions[]` — `[before, phrase, after, answer]` with an optional 5th element for a custom hint. `answer` is lower-case and must appear in `answerOptions`.

Behaviour: the bold phrase is colour-coded by its answer's part of speech; choosing a word swaps it into the sentence, shows the original phrase below, and reads the sentence aloud; 💡 filters the menu to the answer's part of speech; 3 checks, progress pips, adult-unlockable extra check, autosave, double-tap Clear, Export / Print (shared behaviour below).

Output path: `worksheets/{child}/YYYY-MM-DD-wordly-wise-lesson-{N}b-just-the-right-word.html`.

Reference instance: none yet; the template ships with Lesson 7B content (from `worksheets/christina/archive/2026-11-02-wordly-wise-lesson-7b-just-the-right-word.html`).

### Activity 9: Applying Meanings

**Template:** `activities/applying-meanings/template.html` (see its `README.md`)

Shape: the "C" section of a Wordly Wise lesson (Worksheet Type 4). Each question has four lettered choices and **one to four** may be correct; the student taps the letter of every correct answer.

Config:
- `meta` — `lessonLabel`, `title`, `instructions`, `wordListLabel`, `storageKey`, `backHref`, `backLabel`, `bookLabel`, `printTitle`, `studentName`
- `words[]` — `word` + `senses[]` (`form`, `pos` of `n`/`v`/`adj`/`adv`, `num`, `definition`, `example`); powers the word bank and tap-for-definition. Include every word in the lesson's word bank.
- `formPairs` — word → inflected forms that should be tappable; the lesson word in each question must be listed
- `questions[]` — `[question, [4 choices in printed order], "correct letters", hint]`, e.g. `"bcd"` (order irrelevant). The correct letters come from the edition-matched publisher key, never inferred.

Behaviour: letters toggle independently of the 🔊 buttons; a question is answered once any letter is selected and correct only on an exact set match; lesson words in questions and choices are tappable for definitions; 3 checks, progress pips, adult-unlockable extra check, autosave, double-tap Clear (shared behaviour below). Export / Print follows `Print / Export — Applying Meanings In-Place Selection` in `framework/INTERACTION_PATTERNS.md` (bold lesson word, two-column choices, chosen answers bold + underlined, no key).

Output path: `worksheets/{child}/YYYY-MM-DD-wordly-wise-lesson-{N}c-applying-meanings.html`.

Reference instance: none yet; the template ships with Lesson 7C content (from `worksheets/christina/archive/2026-11-02-wordly-wise-lesson-7c-applying-meanings.html`).

### Activity 10: Word Study: Matching

**Template:** `activities/word-study-matching/template.html` (see its `README.md`)

Shape: a "Word Study" section (usually D) where each of N printed definitions is matched to one word from a short printed bank of about N words, e.g. the prefix exercise 11D (*mono-* / *uni-*). Not Type 11 (sentence blanks with a 30-word shared bank) and not Activity 8 (bold phrase + lesson word list).

Config:
- `meta` — `lessonLabel`, `title`, `instructions` (screen/read-aloud; say "tap the blank", no hyphens on prefixes), `printInstructions` (directions exactly as printed), `storageKey`, `backHref`, `backLabel`, `bookLabel`, `wordListLabel`, `printTitle`, `studentName`
- `bank[]` — the printed word list, in printed order
- `items[]` — `{ clue, answer, hint }`; `answer` must be in `bank`; `hint` names the word-part concept and never contains the answer

Behaviour: the word list at the top only speaks (no definitions: these words are not on the lesson list and the clues are the definitions); tapping a blank opens a picker of every bank word, each with its own 🔊 and a neutral "used" marker; choosing a word reads definition + word aloud after about 300 ms; 3 checks, progress pips, adult-unlockable extra check, autosave, double-tap Clear (shared behaviour below). Export / Print puts the student name large and boxed in the upper right on the same row as the title, then the directions as printed, the word list, and each definition with the chosen word bold + underlined (no key).

Output path: `worksheets/{child}/YYYY-MM-DD-wordly-wise-lesson-{N}d-word-study-{topic}.html` (e.g. `…-11d-word-study-prefixes.html`).

Reference instance: `worksheets/christina/2026-12-07-wordly-wise-lesson-11d-word-study-prefixes.html`; the template ships with the same Lesson 11D content.

### Shared built-in behaviour (Activities 3, 4, 7, 8, 9 and 10)

- Whole-worksheet review with 3 checks; a warning (no check spent) for unanswered items
- Progress pips: gray unanswered, blue answered/edited, green correct, red needs another look
- Adult code-gated "add one more check" (see `INTERACTION_PATTERNS.md`)
- Word-bank definition pop-up: each sense card has a green ▶ that reads the whole card, and the **Definition** row and **Example** row are each their own tap/keyboard target (`role="button"`, 44px min) that reads only that text — never the label word. Every template with a word bank must use this (see "Tap-to-read individual parts" in `INTERACTION_PATTERNS.md`).
- Tap any prompt/choice to hear it; autosave to localStorage; double-tap Clear; Export / Print
