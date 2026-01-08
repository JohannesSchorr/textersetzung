import tkinter
import functools
import tomllib
import datetime

import pynput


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

def copy_text_to_clipboard(keyboard: pynput.keyboard.Controller):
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

def right(keyboard: pynput.keyboard.Controller):
    keyboard.press(pynput.keyboard.Key.right)
    keyboard.release(pynput.keyboard.Key.right)

def get_last_word(keyboard: pynput.keyboard.Controller, abbreviations: dict[str, str]) -> str:
    key_lengths = [len(key) for key in abbreviations.keys()]
    max_length = max(key_lengths)

    # mark text
    mark_text(keyboard, num_chars=max_length)
    # copy text to clipboard
    copy_text_to_clipboard(keyboard)
    # get text from clipboard
    text = get_text_from_clipboard()
    right(keyboard)
    return text.strip().split()[-1] if text.strip() else ""

def replace_last_word_by_abbreviation(keyboard: pynput.keyboard.Controller, last_word: str, abbreviations: dict[str, str]):
    mark_text(keyboard, num_chars=len(last_word))
    if (long_word := abbreviations.get(last_word.lower())) is not None:
        keyboard.type(f"{long_word}")
    else: 
        right(keyboard)
        print(f"No abbreviation found for '{last_word}'")

def check_text(abbreviations: dict[str, str], key: pynput.keyboard.Key):
    """
    Function to be called on key release.
    """
    
    if key == pynput.keyboard.Key.f4: 
        keyboard = pynput.keyboard.Controller()      
        last_word = get_last_word(keyboard, abbreviations)
        if last_word in ["heute", "gestern", "morgen"]: 
            date = datetime.date.today()
            if last_word == "gestern":
                date -= datetime.timedelta(days=1)
            elif last_word == "morgen":
                date += datetime.timedelta(days=1)
            formatted_date = date.strftime("%y%m%d")
            mark_text(keyboard, num_chars=len(last_word))
            keyboard.type(formatted_date)
        else:
            replace_last_word_by_abbreviation(keyboard, last_word, abbreviations)

def main(abbreviations_path: str):
    with open(abbreviations_path, "rb") as f:
        abbreviations = tomllib.load(f)
    start_keyboard_listener(abbreviations)
