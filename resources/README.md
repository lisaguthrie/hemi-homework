# Shared resources

Reusable reference data that more than one worksheet, activity or tool needs. Built HTML stays self-contained: data is **copied into** each page's config block, but always copied *from here*, never re-read from a scan.

## `vocab/{series}/lesson-NN.json` — vocabulary word lists

One canonical file per lesson (currently `vocab/wordly-wise-book6/`). It holds every lesson word with its senses, so a definition is typed in once.

```json
{
  "series": "wordly-wise-book6",
  "lesson": 10,
  "wordListLabel": "Word List 10",
  "words": [
    { "word": "anticipate",
      "senses": [ { "form": "anticipate", "pos": "v", "num": "1", "definition": "…", "example": "…" } ] }
  ],
  "formPairs": { "anticipate": ["anticipate", "anticipated", "anticipation"] }
}
```

- `words[]` has exactly the shape the activity templates use (`word` + `senses[]` with `form`, `pos` of `n`/`v`/`adj`/`adv`, `num`, `definition`, `example`). Copy entries verbatim.
- `formPairs` (optional) lists every inflected form that appears in that lesson's exercises.
- One file per lesson. If several exercise parts disagree about a definition, fix it **here** and run `sync`.

### Review words: earlier-lesson vocabulary reused in a later exercise

Exercises sometimes use words from earlier lessons (Lesson 10B question 2 offers *minute* and *elusive*, from Lessons 6 and 4). Those words are not in the current word bank, but the student should still be able to tap them for a definition.

A worksheet's `activityConfig` therefore has two arrays:

| Array | Contents | Word bank? | Tap-for-definition? |
|---|---|---|---|
| `words[]` | the current lesson's list | yes | yes |
| `reviewWords[]` | earlier-lesson words that appear in this exercise | **no** | yes — the pop-up is headed "review word, Lesson N" |

A `reviewWords[]` entry is a resource entry plus `"review": true`, `"fromLesson": N`, and `"forms": [...]` (every surface form that appears in the exercise, e.g. `["elude", "elusive"]`; the key is the **headword**, so *elusive* is found under *elude*).

Only list a review word when the exercise really uses it as vocabulary. A common word that merely appears in a sentence (*minute* in "a minute ago", *present*, *last*) would become a tappable link there too.

Templates that support `reviewWords`: Finding Meanings, Applying Meanings, Making Connections, Determining Meanings, Completing Sentences. Using Words in Context and Just the Right Word only ever show the lesson's own words, so they don't need it. Instances built before this change must be patched or rebuilt before `reviewWords` does anything, because each page embeds its own copy of the template script.

## Workflow

1. **New lesson:** after reading the scan for the first part, write `resources/vocab/{series}/lesson-NN.json` (or run `python runners/vocab.py ingest <built-worksheet.html>` once a worksheet exists). For every later part of that lesson, **do not re-read the word list from the scan** — copy `words`/`formPairs` from this file.
2. **Review words:** look at the exercise's prompts, stems and answer options. For any word that is not on the current list, look it up (`python runners/vocab.py lookup <word>` or Grep `resources/vocab/`) and add it with `add-review`. `python runners/vocab.py scan <html>` lists candidates in context.
3. **Correcting a definition:** edit the lesson file, then `python runners/vocab.py sync worksheets/{child}/<files>.html`.

If you can't run commands (for example the `worksheet-coach` agent), do the same by hand with Read / Grep / Write: the files are plain JSON.

## `runners/vocab.py`

```bash
python runners/vocab.py ingest <html...> [--force]   # save words from built worksheets into resources/
python runners/vocab.py lookup minute elusive [--json] [--before N]
python runners/vocab.py scan <html>                  # earlier-lesson words used but not defined
python runners/vocab.py add-review <html> <word...>  # add reviewWords (patches the data block only)
python runners/vocab.py sync <html...> [--dry-run]   # rewrite words/reviewWords from resources/
```

`ingest` refuses to overwrite an existing lesson file (it reports which words differ); use `--force` to replace it. It skips files whose `meta.lessonLabel` disagrees with the filename.

## Coverage

Lessons **4, 6, 7, 8, 9, 10, 11** were seeded from existing worksheets. Lessons **1, 2, 3** were transcribed directly from the scans in `incoming/`. Lesson 5 is not seeded (its worksheet stores definitions in an older layout that can't be split into definition + example automatically); add it with `ingest` or by hand if a later exercise needs those words.
