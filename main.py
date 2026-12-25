

import json
import random
import tkinter as tk
import tkinter.font as tkfont
import unicodedata
from pathlib import Path
from tkinter import messagebox

HERE = Path(__file__).resolve().parent
DATA_DIR = HERE / "data"
STATS_FILE = HERE / "stats.json"


def load_chars() -> list:
    """Read data/lessonNN.json and return (hanzi, pinyin, lesson, from_notes) tuples."""
    chars = []
    for path in sorted(DATA_DIR.glob("lesson*.json")):
        lesson = json.loads(path.read_text(encoding="utf-8"))
        for c in lesson["new_characters"]:
            chars.append((c["hanzi"], c["pinyin"], lesson["lesson"], c["from_notes"]))
    return chars


CHARS = load_chars()
LESSONS = sorted({c[2] for c in CHARS})
HANZI_FONTS = ("Microsoft YaHei", "SimSun", "Noto Sans CJK SC", "PingFang SC", "TkDefaultFont")
RED, GREEN, GREY = "#c8102e", "#1f8a4c", "#6b6b70"


# ---------------------------------------------------------------- pinyin ----
def clean(text: str) -> str:
    """Lower-case, remove tone marks, turn ü into v, drop spaces and apostrophes."""
    text = unicodedata.normalize("NFD", text.lower())
    text = text.replace("u\u0308", "v").replace("ü", "v")
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    return "".join(ch for ch in text if ch not in " '’-")


def plain(pinyin: str) -> str:
    """Pinyin for display: tone marks removed (the umlaut of u-umlaut is kept).
    A character with two readings shows both: 'jué/jiào' -> 'jue / jiao'."""
    shown = []
    for part in pinyin.split("/"):
        text = unicodedata.normalize("NFD", part)
        text = "".join(ch for ch in text if not unicodedata.combining(ch) or ch == "\u0308")
        text = unicodedata.normalize("NFC", text)
        if text not in shown:
            shown.append(text)
    return " / ".join(shown)


def accepted_answers(pinyin: str) -> set:
    """Every spelling that counts as correct for one character."""
    answers = set()
    for part in pinyin.split("/"):
        base = clean(part)
        answers |= {base, base.replace("v", "u")}      # nv or nu
    return answers


# ----------------------------------------------------------------- stats ----
def load_stats() -> dict:
    try:
        return json.loads(STATS_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def save_stats(stats: dict) -> None:
    try:
        STATS_FILE.write_text(json.dumps(stats, ensure_ascii=False, indent=1), encoding="utf-8")
    except OSError:
        pass


def weakness(stats: dict, hanzi: str) -> float:
    """Share of wrong answers, smoothed so unseen characters sit in the middle (0.5)."""
    s = stats.get(hanzi, {"ok": 0, "bad": 0})
    return (s["bad"] + 1) / (s["ok"] + s["bad"] + 2)


# ------------------------------------------------------------------- app ----
class QuizApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("HSK 1 Character Quiz")
        self.geometry("640x560")
        self.minsize(560, 500)
        self.stats = load_stats()
        self.hanzi_font = self.pick_font()

        self.lesson_vars = {n: tk.BooleanVar(value=True) for n in LESSONS}
        self.cumulative_var = tk.BooleanVar(value=True)
        self.notes_var = tk.BooleanVar(value=True)
        self.weak_var = tk.BooleanVar(value=True)

        self.queue, self.missed = [], []
        self.index = self.right = self.wrong = 0
        self.waiting = False          # True while the answer is being shown

        self.container = tk.Frame(self, padx=20, pady=16)
        self.container.pack(fill="both", expand=True)
        self.show_setup()

    def pick_font(self) -> str:
        available = set(tkfont.families())
        for name in HANZI_FONTS:
            if name in available:
                return name
        return "TkDefaultFont"

    def clear(self):
        for child in self.container.winfo_children():
            child.destroy()

    #   setup screen
    def show_setup(self):
        self.clear()
        c = self.container
        tk.Label(c, text="HSK 1 Character Quiz", font=("Segoe UI", 18, "bold")).pack(anchor="w")
        tk.Label(c, fg=GREY, justify="left", text=(
            "Choose the lessons you want to practise, then press Start.\n"
            "With \"Include earlier lessons\" ticked, picking a lesson also picks every lesson before it.\n"
            "Type the pinyin of the character (tones are not needed) and press Enter.\n"
            "For ü, type v or u. Spaces and apostrophes are ignored."
        )).pack(anchor="w", pady=(4, 12))

        grid = tk.LabelFrame(c, text="Lessons", padx=10, pady=8)
        grid.pack(fill="x")
        for n, var in self.lesson_vars.items():
            count = sum(1 for w in CHARS if w[2] == n and not w[3])
            tk.Checkbutton(grid, text=f"Lesson {n} ({count})", variable=var,
                           command=lambda n=n: self.lesson_clicked(n)).grid(row=(n - 1) // 5, column=(n - 1) % 5, sticky="w", padx=4)

        row = tk.Frame(c)
        row.pack(fill="x", pady=8)
        tk.Button(row, text="Select all", command=lambda: self.set_all(True)).pack(side="left")
        tk.Button(row, text="Clear", command=lambda: self.set_all(False)).pack(side="left", padx=6)

        tk.Checkbutton(c, text="Include earlier lessons (lesson 4 = lessons 1 to 4)",
                       variable=self.cumulative_var,
                       command=self.cumulative_toggled).pack(anchor="w")
        for text, var in (("Include the numbers 一 to 十 (lesson 5 notes)", self.notes_var),
                          ("Put the characters I often miss first", self.weak_var)):
            tk.Checkbutton(c, text=text, variable=var, command=self.update_count).pack(anchor="w")

        bottom = tk.Frame(c)
        bottom.pack(fill="x", pady=14)
        tk.Button(bottom, text="Start", bg=RED, fg="white", width=12,
                  command=lambda: self.start(self.selected_chars())).pack(side="left")
        self.count_label = tk.Label(bottom, fg=GREY)
        self.count_label.pack(side="left", padx=10)
        tk.Button(bottom, text="Reset my statistics", command=self.reset_stats).pack(side="right")
        self.update_count()

    def lesson_clicked(self, n: int):
        if self.cumulative_var.get():
            upto = n if self.lesson_vars[n].get() else n - 1   # unticking n keeps 1..n-1
            for m, var in self.lesson_vars.items():
                var.set(m <= upto)
        self.update_count()

    def cumulative_toggled(self):
        if self.cumulative_var.get():
            ticked = [n for n, var in self.lesson_vars.items() if var.get()]
            if ticked:
                self.lesson_clicked(max(ticked))
        self.update_count()

    def set_all(self, value: bool):
        for var in self.lesson_vars.values():
            var.set(value)
        self.update_count()

    def selected_chars(self) -> list:
        lessons = {n for n, var in self.lesson_vars.items() if var.get()}
        return [w for w in CHARS if w[2] in lessons and (self.notes_var.get() or not w[3])]

    def update_count(self):
        lessons = [n for n, var in self.lesson_vars.items() if var.get()]
        if not lessons:
            label = "no lesson selected"
        elif self.cumulative_var.get() and lessons == list(range(1, max(lessons) + 1)):
            label = f"lessons 1 to {max(lessons)}" if max(lessons) > 1 else "lesson 1"
        else:
            label = "lessons " + ", ".join(map(str, lessons))
        self.count_label.config(text=f"{len(self.selected_chars())} characters selected ({label})")

    def reset_stats(self):
        if messagebox.askyesno("Reset statistics", "Forget which characters you have got right or wrong?"):
            self.stats = {}
            save_stats(self.stats)

    # ----------------------------------------------------------- quiz screen
    def start(self, chars: list):
        if not chars:
            messagebox.showinfo("No lessons", "Please choose at least one lesson.")
            return
        self.queue = random.sample(chars, len(chars))
        if self.weak_var.get():
            # most-missed characters first, with a little randomness among equals
            self.queue.sort(key=lambda w: -weakness(self.stats, w[0]) + random.uniform(-0.1, 0.1))
        self.index = self.right = self.wrong = 0
        self.missed = []
        self.build_quiz()
        self.next_word()

    def build_quiz(self):
        self.clear()
        c = self.container
        self.progress = tk.Label(c, fg=GREY)
        self.progress.pack(anchor="w")
        self.lesson_label = tk.Label(c, fg=GREY)
        self.lesson_label.pack(pady=(10, 0))
        self.hanzi_label = tk.Label(c, font=(self.hanzi_font, 110))
        self.hanzi_label.pack()
        self.entry = tk.Entry(c, font=("Segoe UI", 18), justify="center", width=20)
        self.entry.pack(pady=12)
        self.entry.bind("<Return>", lambda e: self.submit())
        self.feedback = tk.Label(c, font=("Segoe UI", 13), justify="center")
        self.feedback.pack()
        self.pinyin_label = tk.Label(c, font=("Segoe UI", 22))
        self.pinyin_label.pack()
        buttons = tk.Frame(c)
        buttons.pack(pady=10)
        tk.Button(buttons, text="Show answer", command=self.give_up).pack(side="left", padx=4)
        tk.Button(buttons, text="Stop", command=self.show_results).pack(side="left", padx=4)

    def next_word(self):
        if self.index >= len(self.queue):
            self.show_results()
            return
        hanzi, _, lesson, notes = self.queue[self.index]
        self.waiting = False
        self.progress.config(text=f"Character {self.index + 1} of {len(self.queue)}    "
                                  f"Correct: {self.right}    Wrong: {self.wrong}")
        self.lesson_label.config(text=f"Lesson {lesson}" + (" (notes)" if notes else ""))
        self.hanzi_label.config(text=hanzi)
        self.feedback.config(text="", fg="black")
        self.pinyin_label.config(text="")
        self.entry.config(state="normal", bg="white")
        self.entry.delete(0, "end")
        self.entry.focus_set()

    def record(self, item, correct: bool):
        s = self.stats.setdefault(item[0], {"ok": 0, "bad": 0})
        s["ok" if correct else "bad"] += 1
        save_stats(self.stats)
        if correct:
            self.right += 1
        else:
            self.wrong += 1
            self.missed.append(item)

    def reveal(self, correct: bool, typed: str):
        pinyin = self.queue[self.index][1]
        self.waiting = True
        if correct:
            self.feedback.config(text="Correct", fg=GREEN)
            self.entry.config(bg="#e6f4ea")
        else:
            said = f' (you typed "{typed}")' if typed else ""
            self.feedback.config(text="Wrong" + said, fg=RED)
            self.entry.config(bg="#fbe9ec")
        self.pinyin_label.config(text=f"{plain(pinyin)}\nPress Enter to continue")

    def submit(self):
        if self.waiting:
            self.index += 1
            self.next_word()
            return
        typed = self.entry.get().strip()
        if not typed:
            return
        word = self.queue[self.index]
        correct = clean(typed) in accepted_answers(word[1])
        self.record(word, correct)
        self.reveal(correct, typed)

    def give_up(self):
        if not self.waiting:
            self.record(self.queue[self.index], False)
            self.reveal(False, "")
        self.entry.focus_set()

    # -------------------------------------------------------- results screen
    def show_results(self):
        self.clear()
        c = self.container
        done = self.right + self.wrong
        score = f"{self.right} / {done} correct" + (f" ({round(100 * self.right / done)}%)" if done else "")
        tk.Label(c, text=score, font=("Segoe UI", 18, "bold")).pack(anchor="w")

        if self.missed:
            tk.Label(c, text="Characters to review:", fg=GREY).pack(anchor="w", pady=(10, 4))
            box = tk.Text(c, height=14, font=(self.hanzi_font, 13), wrap="none")
            for hanzi, pinyin, lesson, _ in dict.fromkeys(self.missed):
                box.insert("end", f"{hanzi}\t{plain(pinyin)}\t(L{lesson})\n")
            box.config(state="disabled")
            box.pack(fill="both", expand=True)
        else:
            tk.Label(c, text="Nothing missed.", fg=GREEN).pack(anchor="w", pady=10)

        row = tk.Frame(c)
        row.pack(fill="x", pady=12)
        if self.missed:
            tk.Button(row, text="Retry the ones I missed", bg=RED, fg="white",
                      command=lambda: self.start(list(dict.fromkeys(self.missed)))).pack(side="left")
        tk.Button(row, text="Back to lessons", command=self.show_setup).pack(side="left", padx=6)


if __name__ == "__main__":
    QuizApp().mainloop()
