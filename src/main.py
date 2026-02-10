import tkinter
import functools
import tomllib
import datetime
import re
import difflib
import tkinter.messagebox as msg

import pynput


split_compile = re.compile(r" |\_|\n")


def start_keyboard_listener(abbreviations: dict[str, str]):
    """
    Starts a keyboard listener that triggers check_text function on key release.
    """
    print("Keyboard listener started. Press F4 to expand abbreviations.")
    check_text_with_abbreviations = functools.partial(check_text, abbreviations)
    with pynput.keyboard.Listener(
        on_press=check_text_with_abbreviations,
    ) as listener: 
        listener.join()

def copy_markedtext_to_clipboard(keyboard: pynput.keyboard.Controller):
    """
    Copies selected text to clipboard.
    """
    ctrl = pynput.keyboard.Key.ctrl
    keyboard.press(ctrl)
    keyboard.press('c')
    keyboard.release('c')
    keyboard.release(ctrl)

def mark_text(keyboard: pynput.keyboard.Controller, num_chars: int = 3):
    """
    Marks the last three characters to the left of the cursor.
    """
    keyboard.press(pynput.keyboard.Key.shift)
    for _ in range(num_chars): 
        keyboard.press(pynput.keyboard.Key.left)
        keyboard.release(pynput.keyboard.Key.left)
    keyboard.release(pynput.keyboard.Key.shift)

def get_text_from_clipboard() -> str:
    """
    Retrieves text from the clipboard.
    """
    tk = tkinter.Tk()
    tk.withdraw()  # Hide the main window
    tk.update()
    tk.update()
    text = tk.clipboard_get()
    tk.destroy()
    return text

def right(keyboard: pynput.keyboard.Controller, num_chars: int = 1):
    for _ in range(num_chars): 
        keyboard.press(pynput.keyboard.Key.right)
        keyboard.release(pynput.keyboard.Key.right)

def left(keyboard: pynput.keyboard.Controller, num_chars: int = 1):
    for _ in range(num_chars): 
        keyboard.press(pynput.keyboard.Key.left)
        keyboard.release(pynput.keyboard.Key.left)

def get_last_word(keyboard: pynput.keyboard.Controller, abbreviations: dict[str, str]) -> str:
    key_lengths = [len(key) for key in abbreviations.keys()]
    max_length = max(key_lengths)

    mark_text(keyboard, num_chars=max_length)
    copy_markedtext_to_clipboard(keyboard)
    text = get_text_from_clipboard()
    left(keyboard)
    right(keyboard, num_chars=len(text))
    return split_compile.split(text.strip())[-1] if text.strip() else ""

def replace_last_word_by_abbreviation(keyboard: pynput.keyboard.Controller, last_word: str, abbreviations: dict[str, str]):
    if (long_word := abbreviations.get(last_word.lower())) is not None:
        backspace(keyboard, num_chars=len(last_word))
        keyboard.type(f"{long_word}")
    else: 
        print(f"No abbreviation found for '{last_word}'")
        if (closest_match := find_closest_match(last_word.lower(), list(abbreviations.keys()))) is not None:
            print(f"Did you mean '{closest_match}'?")
            msg.showinfo(
                title="Abkürzung nicht gefunden", 
                message=f"Keine Abkürzung für '{last_word}' gefunden.\nMeinten Sie vielleicht '{closest_match}'?"
            )

def find_closest_match(word: str, abbreviations: dict[str, str]) -> str | None:
    """
    Finds the closest matching abbreviation key to the given word.
    Returns None if no close match is found.
    """
    matches = difflib.get_close_matches(word, abbreviations, n=1, cutoff=0.8)
    return matches[0] if matches else None

def check_text(abbreviations: dict[str, str], key: pynput.keyboard.Key):
    """
    Function to be called on key release.
    """
    
    if key == pynput.keyboard.Key.f4: 
        keyboard = pynput.keyboard.Controller()      
        last_word = get_last_word(keyboard, abbreviations)
        abbreviations_plus_dates = abbreviations.copy() | dates()
        replace_last_word_by_abbreviation(keyboard, last_word, abbreviations_plus_dates)

def dates() -> dict[str, str]:
    today = datetime.date.today()
    yesterday = today - datetime.timedelta(days=1)
    tomorrow = today + datetime.timedelta(days=1)
    return {
        "heute": today.strftime("%y%m%d"),
        "gestern": yesterday.strftime("%y%m%d"),
        "morgen": tomorrow.strftime("%y%m%d"),
        "datumheute": today.strftime("%d.%m.%Y"),
        "datumgestern": yesterday.strftime("%d.%m.%Y"),
        "datummorgen": tomorrow.strftime("%d.%m.%Y"),
        "heutedatum": today.strftime("%d.%m.%Y"),
        "gesterndatum": yesterday.strftime("%d.%m.%Y"),
        "morgendatum": tomorrow.strftime("%d.%m.%Y"),
    }

def delete_marked_text(keyboard: pynput.keyboard.Controller):
    """
    Deletes the currently marked text.
    """
    keyboard.press(pynput.keyboard.Key.delete)
    keyboard.release(pynput.keyboard.Key.delete)

def backspace(keyboard: pynput.keyboard.Controller, num_chars: int = 1):
    for _ in range(num_chars): 
        keyboard.press(pynput.keyboard.Key.backspace)
        keyboard.release(pynput.keyboard.Key.backspace)

def main(abbreviations_path: str):
    with open(abbreviations_path, "rb") as f:
        abbreviations = tomllib.load(f)
    start_keyboard_listener(abbreviations)
