# 👻 Yokai Caretaker

A small retro-style **Japanese learning game** written in Python with [Pyxel](https://github.com/kitao/pyxel).
You look after a friendly Yokai by chatting with it in **Romaji**, teaching it new words, quizzing yourself, and keeping it fed. The more Japanese you practise, the happier it gets.

> Final project for **Computer Programming Exercise** (Electrical Engineering and Computer Science, Kyushu University). Author: **Zarif Khan**.

---

## ✨ Features

| Action | What it does |
|--------|--------------|
| **Talk** | Type a sentence in Romaji in the terminal. The Yokai scans it for words it knows and replies. If it doesn't understand, it asks you to teach it a reply on the spot. |
| **Teach** | Add new trigger words and replies to the Yokai's vocabulary, like adding cards to a flashcard deck. |
| **Quiz** | The Yokai picks a random word it knows and asks what it means. Correct answers: **+10 happiness**; wrong answers: **−10**. |
| **Feed** | Restores **+20 hunger** (max 100). |
| **Save / Load** | Saves happiness and hunger to `yokai_save.txt` and loads them back. Load is also how you recover from a Game Over. |

- **Fuzzy matching:** Talk and Quiz use [TheFuzz](https://github.com/seatgeek/thefuzz) (Levenshtein distance), so small typos still count. A known word buried in a longer sentence is still recognized (similarity ≥ 80).
- **Self-expanding vocabulary:** every word you teach is saved straight away to `vocabulary.txt`, so the Yokai remembers it next time.
- **Moods:** the Yokai smiles when it's happy and well-fed, frowns when it's sad or hungry, and looks neutral otherwise.
- **Hunger and Game Over:** hunger drops slowly over time. Below 30 hunger, happiness starts to fall too. At 0 happiness it's **Game Over**, and only Load works.

---

## 🚀 Getting Started

### Requirements
- Python 3.12 or newer
- `pyxel`
- `thefuzz`

### Install
```bash
# (optional) create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt   # or: pip install pyxel thefuzz
```

### Run
```bash
python game.py
```

The game opens a small Pyxel window. **Keep the terminal visible:** Talk, Teach and Quiz take their input there, and the game window shows `--> Check terminal ... <--` when it's waiting for you.

---

## 🎮 How to Play

1. Click **Talk** and type something in Romaji, e.g. `konnichiwa yokai-san!`
2. If the Yokai knows any of the words, it answers and gets happier.
3. If it doesn't, it says *"Sumimasen, wakarimasen…"* and asks you to teach it:
   ```
   What specific Romaji word should trigger a reply?: neko
   What should I reply when you say 'neko'?: Neko! (Cat)
   ```
4. Use **Quiz** to test yourself on the words it has learned.
5. Click **Feed** now and then so it doesn't go hungry.
6. Click **Save** to keep your progress.

### Starter vocabulary
On first run, the game creates `vocabulary.txt` with:

| Trigger | Yokai reply |
|---------|-------------|
| `konnichiwa` | Konnichiwa, genki desuka? (Hello, how are you?) |
| `arigatou` | Dou itashimashite! (You're welcome!) |
| `inu` | Inu! (Dog) |

---

## 📁 Project Structure

```
yokai/
├── game.py            # the whole game
├── requirements.txt   # dependencies
├── vocabulary.txt     # learned words (created on first run, not tracked)
└── yokai_save.txt     # saved stats: "happiness,hunger" (created by Save, not tracked)
```

### File formats
- **`vocabulary.txt`**: one entry per line: `trigger|reply|happiness_reward`
  ```
  inu|Inu! (Dog)|15
  ```
- **`yokai_save.txt`**: a single line: `happiness,hunger`
  ```
  195,100
  ```

### Code overview
| Class | Role |
|-------|------|
| `Button` | Draws a clickable rectangle and checks mouse hits (Pyxel has no built-in widgets). |
| `TextLog` | Wraps messages and keeps the last 3 lines on screen. |
| `Yokai` | Holds happiness, hunger and mood; loads and saves the vocabulary; draws the Yokai. |
| `App` | Sets up Pyxel, the buttons and the main `update` / `draw` loop. Runs terminal prompts on background threads so the game window doesn't freeze. |

---

## ⚠️ Known Issues

- **The Teach button crashes its background thread.** `action_teach` calls `self.get_terminal_teach`, which isn't defined yet. The thread fails and `waiting_for_input` stays `True`, so Talk and Quiz stop responding until you restart. For now, teach new words through **Talk**: say something the Yokai doesn't know.
- Happiness has no upper limit (hunger is capped at 100).
- Save/Load stores only the stats. The vocabulary is always saved automatically.

---

## 🛠️ Built With
- [Pyxel](https://github.com/kitao/pyxel): retro game engine for Python
- [TheFuzz](https://github.com/seatgeek/thefuzz): fuzzy string matching
