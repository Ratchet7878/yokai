import pyxel
import threading
import random
import os
import textwrap
from thefuzz import fuzz

#before running: please run pip install pyxel and pip install thefuzz on your terminal

SAVE_FILE = "yokai_save.txt"
VOCAB_FILE = "vocabulary.txt" 

class Button:
    def __init__(self, x, y, w, h, text, action):
        self.x = x
        self.y = y
        self.w = w
        self.h = h
        self.text = text
        self.action = action
        self.color = 5
        self.text_color = 7

    def draw(self):
        pyxel.rect(self.x, self.y, self.w, self.h, self.color)
        pyxel.text(self.x + 4, self.y + 3, self.text, self.text_color)

    def is_clicked(self, mx, my):
        if self.x <= mx <= self.x + self.w and self.y <= my <= self.y + self.h:
            return True
        return False

class TextLog:
    def __init__(self, max_lines=3):
        self.messages = []
        self.max_lines = max_lines

    def add(self, message):
        wrapped_lines = textwrap.wrap(message, width=35)
        self.messages.extend(wrapped_lines)
        
        while len(self.messages) > self.max_lines:
            self.messages.pop(0)

    def draw(self, x, y):
        for i, msg in enumerate(self.messages):
            pyxel.text(x, y + (i * 10), msg, 7)

class Yokai:
    def __init__(self):
        self.happiness = 50
        self.hunger = 50
        self.mood = "neutral"
        self.vocabulary = self.load_vocabulary()

    def load_vocabulary(self):
        """Loads words from the text file[cite: 1]."""
        vocab = {}
        if os.path.exists(VOCAB_FILE):
            with open(VOCAB_FILE, "r", encoding="utf-8") as f:
                for line in f:
                    parts = line.strip().split("|")
                    if len(parts) == 3:
                        vocab[parts[0]] = [parts[1], int(parts[2])]
        else:
            vocab = {
                "konnichiwa": ["Konnichiwa, genki desuka? (Hello, how are you?)", 10],
                "arigatou": ["Dou itashimashite! (You're welcome!)", 10],
                "inu": ["Inu! (Dog)", 15]
            }
            self.save_vocabulary(vocab)
        return vocab

    def save_vocabulary(self, vocab=None):
        if vocab is None:
            vocab = self.vocabulary
            
        with open(VOCAB_FILE, "w", encoding="utf-8") as f:
            for word, data in vocab.items():
                f.write(f"{word}|{data[0]}|{data[1]}\n")

    def update_mood(self):
        if self.happiness <= 0:
            self.mood = "sad"
        elif self.happiness > 70 and self.hunger > 30:
            self.mood = "happy"
        elif self.happiness < 30 or self.hunger < 20:
            self.mood = "sad"
        else:
            self.mood = "neutral"

    def draw(self, x, y):
        self.update_mood()
        
        pyxel.circ(x, y, 15, 11) 
        pyxel.rect(x - 15, y, 31, 15, 11) 
        
        pyxel.circ(x - 5, y - 2, 2, 0)
        pyxel.circ(x + 5, y - 2, 2, 0)

        if self.mood == "happy":
            pyxel.rect(x - 3, y + 4, 7, 2, 0)
            pyxel.pset(x - 4, y + 3, 0)
            pyxel.pset(x + 4, y + 3, 0)
        elif self.mood == "sad":
            pyxel.circ(x, y + 5, 2, 0) 
        else:
            pyxel.line(x - 3, y + 5, x + 3, y + 5, 0) 


class App:
    def __init__(self):
        pyxel.init(160, 140, title="Yokai Caretaker")
        pyxel.mouse(True)
        
        self.yokai = Yokai()
        self.log = TextLog()
        self.waiting_for_input = False
        
        self.buttons = [
            Button(4, 115, 48, 11, "Talk", self.action_talk),
            Button(56, 115, 48, 11, "Teach", self.action_teach),
            Button(108, 115, 48, 11, "Quiz", self.action_quiz),
            Button(4, 127, 48, 11, "Feed", self.action_feed),
            Button(56, 127, 48, 11, "Save", self.action_save),
            Button(108, 127, 48, 11, "Load", self.action_load)
        ]
        
        self.log.add("A wild Yokai appeared!")
        
        pyxel.run(self.update, self.draw)

    # Buttons

    def action_talk(self):
        if not self.waiting_for_input:
            self.log.add("--> Check terminal to type! <--")
            self.waiting_for_input = True
            threading.Thread(target=self.get_terminal_talk, daemon=True).start()

    def action_teach(self):
        if not self.waiting_for_input:
            self.log.add("--> Check terminal to teach! <--")
            self.waiting_for_input = True
            threading.Thread(target=self.get_terminal_teach, daemon=True).start()

    def action_quiz(self):
        if not self.waiting_for_input:
            self.log.add("--> Check terminal for quiz! <--")
            self.waiting_for_input = True
            threading.Thread(target=self.get_terminal_quiz, daemon=True).start()

    def action_feed(self):
        self.yokai.hunger = min(100, self.yokai.hunger + 20)
        self.log.add("You fed the Yokai!")

    def action_save(self):
        with open(SAVE_FILE, "w") as f:
            f.write(f"{self.yokai.happiness},{self.yokai.hunger}")
        self.log.add("Stats Saved!")

    def action_load(self):
        try:
            with open(SAVE_FILE, "r") as f:
                data = f.read().strip().split(",")
                if len(data) == 2:
                    self.yokai.happiness = int(data[0])
                    self.yokai.hunger = int(data[1])
            self.log.add("Stats Loaded!")
        except (FileNotFoundError, ValueError):
            self.log.add("No save file found.")

    # Terminal tasks

    def get_terminal_talk(self):
        """Conversational loop checking if known triggers exist inside the user's input."""
        print("\n" + "="*40)
        print("TALK MODE: Chat with the Yokai in Romaji.")
        user_input = input("You: ").strip().lower() 
        
        if not user_input:
            self.waiting_for_input = False
            return
            
        known_words = list(self.yokai.vocabulary.keys())
        recognized_triggers = []
        responses = []
        happiness_gained = 0
        

        for known in known_words:
            # Only check words longer than 2 characters to prevent single letters from falsely matching parts of words.
            if len(known) >= 2:
                # partial_ratio checks if 'known' is a substring of the 'user_input'
                score = fuzz.partial_ratio(known, user_input)
                
                if score >= 80:
                    recognized_triggers.append(known)
                    # CRITICAL FIX: Append the Yokai's mapped reply (responses), NOT the trigger!
                    responses.append(self.yokai.vocabulary[known][0])
                    happiness_gained += self.yokai.vocabulary[known][1]

                    
        if recognized_triggers:
            #used for testing
            #print(f"(Fuzzy Multi-Match! Recognized triggers: {', '.join(recognized_triggers)})")
            
            # Combine the actual Yokai replies
            combined_replies = " ".join(responses)
            print(f"Yokai: {combined_replies}")
            
            # Add to the Pyxel text log (truncated to fit the screen)
            self.log.add(f"Yokai: {combined_replies[:30]}...")
                
            self.yokai.happiness += happiness_gained
            
        # Language learning process
        else:
            print("Yokai: Sumimasen, wakarimasen... (Sorry, I don't understand.)")
            self.log.add("Yokai: Sumimasen, wakarimasen...")
            self.yokai.happiness -= 2 
            
            print("\n[Mini-AI Learning]")
            print("Teach the Yokai how to reply to what you just said!")
            new_word = input("What specific Romaji word should trigger a reply?: ").strip().lower()
            
            if new_word:
                new_reply = input(f"What should I reply when you say '{new_word}'?: ").strip()
                if new_reply:
                    self.yokai.vocabulary[new_word] = [new_reply, 15]
                    self.yokai.save_vocabulary()
                    
                    print(f"Got it! I will now reply with '{new_reply}' when you say '{new_word}'.")
                    self.log.add(f"Yokai learned: {new_word}!")
                    self.yokai.happiness += 10 
                else:
                    print("Learning cancelled.")
                    self.log.add("Learning cancelled.")
            else:
                print("Learning cancelled.")
                self.log.add("Learning cancelled.")
                
        if self.yokai.happiness <= 0:
            self.yokai.happiness = 0
            self.log.add("GAME OVER...")
            
        self.waiting_for_input = False

    def get_terminal_quiz(self):
        """Randomly selects a word to quiz the user, forgiving slight typos[cite: 1]."""
        print("\n" + "="*40)
        if not self.yokai.vocabulary:
            self.log.add("No words to quiz!")
            self.waiting_for_input = False
            return
            
        quiz_word = random.choice(list(self.yokai.vocabulary.keys()))
        response_data = self.yokai.vocabulary[quiz_word][0] 
        
        print(f"QUIZ MODE: What does '{quiz_word}' mean or trigger?")
        print("(Hint: Type the Romaji meaning or the English translation)")
        user_answer = input("Your Answer: ").strip().lower()
        
        if not user_answer:
            self.waiting_for_input = False
            return
            
        # fuzz.partial_ratio checks if the answer is inside the response data
        is_meaning_close = fuzz.partial_ratio(user_answer, response_data.lower()) >= 80
        is_word_close = fuzz.ratio(user_answer, quiz_word) >= 80
        
        if is_meaning_close or is_word_close:
            print("Correct!")
            self.log.add("Correct! +10 Happy")
            self.yokai.happiness += 10
        
        else:
            print(f"Wrong! The correct reply/meaning was: {response_data}")
            self.log.add("Wrong! -10 Happy")
            self.yokai.happiness -= 10
            
            if self.yokai.happiness <= 0:
                self.yokai.happiness = 0
                self.log.add("GAME OVER...")
                print("\nGAME OVER! The Yokai is too sad. Load a save to try again.")
                
        self.waiting_for_input = False

    # Pyxel, updating the window

    def update(self):
        if pyxel.btnp(pyxel.MOUSE_BUTTON_LEFT):
            for button in self.buttons:
                if button.is_clicked(pyxel.mouse_x, pyxel.mouse_y):
                    if self.yokai.happiness <= 0 and button.text != "Load":
                        self.log.add("Game Over. Please Load.")
                    else:
                        button.action()

        if self.yokai.happiness > 0 and pyxel.frame_count % 90 == 0:
            self.yokai.hunger -= 1
            if self.yokai.hunger < 30:
                self.yokai.happiness -= 1
                if self.yokai.happiness <= 0:
                    self.yokai.happiness = 0
                    self.log.add("GAME OVER...")

    def draw(self):
        pyxel.cls(1) 
        
        pyxel.rectb(2, 2, 156, 75, 5) 
        pyxel.rectb(2, 78, 156, 35, 13) 
        
        self.yokai.draw(80, 45)
        self.log.draw(5, 81)
        
        for button in self.buttons:
            button.draw()

        stat_color = 8 if self.yokai.happiness <= 0 else 7
        pyxel.text(5, 5, f"Happy: {self.yokai.happiness}", stat_color)
        
        if self.yokai.happiness <= 0:
            pyxel.text(60, 5, "GAME OVER", 8) 
        else:
            pyxel.text(60, 5, "Use Romaji", 10) 
            
        pyxel.text(110, 5, f"Hunger: {self.yokai.hunger}", stat_color)

#dunder function
if __name__ == "__main__":
    App()