# HSK 1 Character Quiz (Python)

A small desktop quiz on the 171 single characters found in the "New Words" list of the
*HSK Standard Course 1* textbook, sorted by lesson.

## Why I recommend it

I study Chinese at school, and I managed to get very good marks by using this app
to practise recognising characters. I recommend that you all practise with it as
often as you can.

## How to run

1. Install Python 3.9 or newer (tkinter is included with the official installers for Windows and macOS).
2. Open a terminal in this folder.
3. Run:

```
python main.py
```

## How to use it

1. Tick a lesson. With **Include earlier lessons** ticked (the default), picking
   lesson 4 also picks lessons 1, 2 and 3, so you always review what came before.
   Untick this option to choose lessons one by one.
2. Choose your options:
   - include the numbers 一 to 十, taught in the notes of lesson 5;
   - put the characters you often miss first.
3. Press **Start**.
4. A character appears. Type its pinyin and press **Enter**. Tone marks are not needed, but they are accepted.
5. The correct pinyin is shown, without tone marks or translation. Press **Enter** again for the next character.
6. At the end, you see your score and the characters to review, with a button to retry only those.

## Typing rules

- For ü, type `v` or `u`: 女 is `nv` or `nu`.
- For a character with two readings, either is accepted: 觉 is `jue` or `jiao`.

## Files

- `main.py`: the quiz window.
- `data/lesson01.json` to `data/lesson15.json`: the new characters of each lesson
  (`hanzi`, `pinyin` with tones for reference,