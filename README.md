# HSK 1 Character Quiz (Python)

A small desktop quiz on the 171 single characters found in the "New Words" list of the
*HSK Standard Course 1* textbook, sorted by lesson.

## How to run

1. Install Python 3.9 or newer (tkinter is included on Windows and macOS).
2. Open a terminal in this folder.
3. Run:

```
python main.py
```

## How to use it

1. Tick a lesson. With **Include earlier lessons** ticked (the default), picking
   lesson 4 also picks lessons 1, 2 and 3, so you always review what came before.
   Untick that option to choose lessons one by one.
2. Choose your options:
   - include the numbers 一 to 十, taught in the notes of lesson 5;
   - put the characters you often miss first.
3. Press **Start**.
4. One character appears. Type its pinyin and press **Enter**. Tones are not needed, but accents are accepted too.
5. The correct pinyin is shown, without tone marks and without any translation. Press **Enter** again for the next character.
6. At the end you see your score and the characters to review, with a button to retry only those.

## Typing rules

- For ü, type `v` or `u`: 女 is `nv` or `nu`.
- A character with two readings accepts either: 觉 is `jue` or `jiao`.

## Files

- `main.py`: the quiz window.
- `data/lesson01.json` to `data/lesson15.json`: the new characters of each lesson
  (`hanzi`, `pinyin` with tones for reference, `from_notes`) and the list of earlier lessons.
  Edit these files to add or correct characters; the quiz reads them at start-up.
- `.gitattributes`: makes GitHub count the JSON files in the language bar and
  highlight them as JSON.
- `.gitignore`: keeps your personal `stats.json` out of the repository.
- `stats.json`: created automatically; it records how often you get each character right or wrong.
  Use **Reset my statistics** on the first screen to clear it.

## What is not included

Proper nouns (北京, 中国, 李月, and so on) and the starred words the book marks
as outside the syllabus (啊, 吧, 给, 好吃, 口, 您, 身体, 问, 也, 一起).
