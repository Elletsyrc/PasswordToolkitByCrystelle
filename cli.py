"""Animated, colorful terminal version (Windows). Run with: py cli.py"""
import msvcrt
import os
import random
import subprocess
import sys
import threading
import time

from strength import analyze
from vault import Vault, generate_password

RAINBOW = [196, 202, 208, 214, 226, 154, 46, 49, 51, 39, 27, 93, 129, 201, 198]
GLYPHS = "ABCDEFGHJKLMNPQRSTUVWXYZ0123456789#$%&*+=?@"
BANNER = r"""
 __     __ _   _   _ _   _____
 \ \   / // \ | | | | | |_   _|
  \ \ / // _ \| | | | |   | |
   \ V // ___ \ |_| | |___| |
    \_//_/   \_\___/|_____|_|
""".strip("\n").split("\n")


def c(text, color):
    return f"\033[1;38;5;{color}m{text}\033[0m"


def rainbow(text, phase=0):
    return "".join(c(ch, RAINBOW[(i // 2 + phase) % len(RAINBOW)])
                   for i, ch in enumerate(text))


def out(text="", end="\n"):
    sys.stdout.write(text + end)
    sys.stdout.flush()


def typed(text, color=51, delay=0.012):
    for ch in text:
        out(c(ch, color), end="")
        time.sleep(delay)
    out()


def header(title):
    out("\033[2J\033[H", end="")
    for i, line in enumerate(BANNER):
        out(rainbow(line, i))
    typed(f"\n  <<< {title} >>>\n", 213)


def matrix_intro():
    width = min(os.get_terminal_size().columns - 1, 70)
    drops = [random.randint(-14, 0) for _ in range(width)]
    out("\033[2J", end="")
    for _ in range(32):
        rows = []
        for y in range(14):
            row = ""
            for x in range(width):
                age = drops[x] - y
                if 0 <= age < 6:
                    color = [231, 120, 46, 40, 34, 22][age]
                    row += c(random.choice(GLYPHS), color)
                else:
                    row += " "
            rows.append(row)
        out("\033[H" + "\n".join(rows))
        drops = [d + 1 if d < 20 else random.randint(-8, 0) for d in drops]
        time.sleep(0.04)


def spinner(message, work):
    """Animate while work() runs in the background. Re-raise its errors."""
    errors = []

    def run():
        try:
            work()
        except (ValueError, OSError) as err:
            errors.append(err)

    thread = threading.Thread(target=run)
    thread.start()
    i = 0
    while thread.is_alive() or i < 15:
        dots = rainbow("=" * (i % 20) + ">", i)
        wheel = "|/-\\"[i % 4]
        out(f"\r  {c(wheel, 226)} {message} {dots}\033[K", end="")
        time.sleep(0.06)
        i += 1
    out()
    if errors:
        raise errors[0]


def key():
    ch = msvcrt.getwch()
    if ch in ("\x00", "\xe0"):
        return {"H": "UP", "P": "DOWN"}.get(msvcrt.getwch(), "")
    if ch == "\x03":
        raise KeyboardInterrupt
    return ch


def read(prompt, hidden=False, on_change=None):
    """Line input. Returns None if Esc is pressed."""
    text = ""
    while True:
        shown = "*" * len(text) if hidden else text
        out(f"\r  {c(prompt, 226)} {shown[-45:]}\033[K", end="")
        if on_change:
            on_change(text)
        ch = key()
        if ch == "\r":
            out()
            return text
        if ch == "\x1b":
            return None
        if ch == "\b":
            text = text[:-1]
        elif len(ch) == 1 and ch.isprintable():
            text += ch


def pause():
    out(c("\n  Press any key to go back...", 244))
    key()


def menu(title, items):
    """Animated menu. Returns the chosen index, or None for Esc."""
    pos, phase = 0, 0
    out("\033[2J", end="")
    while True:
        out("\033[H", end="")
        for i, line in enumerate(BANNER):
            out(rainbow(line, phase + i))
        out("\n  " + rainbow("*~" * 18, phase) + "\n  " + c(title, 213) + "\033[K\n")
        for i, item in enumerate(items):
            if i == pos:
                arrow = [">  ", ">> ", ">>>"][phase % 3]
                out(f"  {c(arrow, 226)} {rainbow(item, phase)}\033[K")
            else:
                out(f"      {c(item, 250)}\033[K")
        out(c("\n  Up/Down + Enter, Esc to go back", 244) + "\033[J")
        phase += 1
        time.sleep(0.09)
        while msvcrt.kbhit():
            ch = key()
            if ch == "UP":
                pos = (pos - 1) % len(items)
            elif ch == "DOWN":
                pos = (pos + 1) % len(items)
            elif ch == "\r":
                return pos
            elif ch == "\x1b":
                return None


def clip(text):
    subprocess.run("clip", input=text.encode("mbcs", "replace"), check=True)


def copy(text):
    clip(text)
    try:
        for left in range(30, 0, -1):
            bar = rainbow("#" * left, left)
            out(f"\r  Copied! Clearing in {left:2}s {bar}\033[K", end="")
            for _ in range(10):
                if msvcrt.kbhit():
                    key()
                    return
                time.sleep(0.1)
    finally:
        clip("")
        out("\r  " + c("Clipboard cleared.", 46) + "\033[K")


def checker():
    header("STRENGTH CHECKER")
    out(c("  Type to see it scored live. Enter or Esc to finish.\n", 244))
    lines = [0]

    def meter(password):
        score, label, tips = analyze(password)
        color = {"Weak": 196, "Fair": 208, "Good": 39, "Strong": 46}.get(label, 244)
        filled = score * 40 // 100
        block = ["", f"  [{c('#' * filled, color)}{'.' * (40 - filled)}]",
                 f"  {c(label.upper(), color)} {score}/100", ""]
        block += [f"  {c('*', 226)} {tip}" for tip in tips]
        out("\n" + "\n".join(block) + "\033[J", end="")
        out(f"\033[{len(block)}F", end="")

    read("Password:", hidden=True, on_change=meter)


def reveal(password):
    """Scramble effect that locks in one character at a time."""
    for i in range(len(password) + 1):
        for _ in range(2):
            noise = "".join(random.choice(GLYPHS) for _ in password[i:])
            out(f"\r  {c(password[:i], 46)}{c(noise, 240)}\033[K", end="")
            time.sleep(0.02)
    out()


def generator():
    header("PASSWORD GENERATOR")
    answer = read("Length 12-64 [20]:")
    if answer is None:
        return
    try:
        length = int(answer or 20)
    except ValueError:
        length = 0
    if not 12 <= length <= 64:
        out(c("  Enter a number from 12 to 64.", 196))
        return pause()
    symbols = (read("Include symbols? [Y/n]:") or "y").lower() != "n"
    password = generate_password(length, symbols=symbols)
    out()
    reveal(password)
    if (read("\n  Copy it? [y/N]:") or "").lower() == "y":
        copy(password)
    pause()


def unlock(vault):
    header("UNLOCK VAULT" if vault.exists() else "CREATE VAULT")
    master = read("Master password:", hidden=True)
    if master is None:
        return False
    try:
        if vault.exists():
            spinner("Decrypting", lambda: vault.unlock(master))
        else:
            if len(master) < 10 or analyze(master)[0] < 50:
                raise ValueError("Use a stronger password of 10+ characters.")
            if read("Confirm it:", hidden=True) != master:
                raise ValueError("The passwords do not match.")
            spinner("Forging vault", lambda: vault.create(master))
    except (ValueError, OSError) as err:
        out(c(f"  X {err}", 196))
        pause()
        return False
    return True


def add_entry(vault):
    header("ADD OR UPDATE ENTRY")
    site = read("Site:")
    if not site or not site.strip():
        return
    user = read("Username:")
    if user is None:
        return
    password = read("Password (empty = generate):", hidden=True)
    if password is None:
        return
    password = password or generate_password()
    spinner("Encrypting", lambda: vault.put(site, user, password))
    typed("  Saved!", 46, 0.05)
    pause()


def open_entry(vault):
    names = [f"{e['site'][:28]}  ({e['username'][:28]})" for e in vault.entries]
    index = menu("YOUR ENTRIES" if names else "NO ENTRIES YET",
                 names[:12] + ["Search by site", "Back"] if len(names) > 12
                 else names + ["Back"])
    if index is None:
        return
    if len(names) > 12 and index == 12:
        header("SEARCH")
        term = (read("Site contains:") or "").lower()
        found = [i for i, e in enumerate(vault.entries)
                 if term and term in e["site"].lower()]
        if not found:
            return
        index = found[0]
    if index >= len(names):
        return
    entry = vault.entries[index]
    action = menu(entry["site"][:40], ["Copy password", "Show password",
                                       "Delete entry", "Back"])
    if action in (None, 3):
        return
    header(entry["site"][:40])
    if action == 0:
        copy(entry["password"])
    elif action == 1:
        reveal(entry["password"])
    elif (read("Type yes to delete:") or "").lower() == "yes":
        spinner("Shredding", lambda: vault.delete(index))
    pause()


def vault_screen():
    vault = Vault()
    if not unlock(vault):
        return
    while True:
        choice = menu("VAULT UNLOCKED",
                      ["Browse entries", "Add or update entry", "Lock vault"])
        if choice == 0:
            open_entry(vault)
        elif choice == 1:
            add_entry(vault)
        else:
            vault.lock()
            return


def main():
    os.system("")  # turns on ANSI colors in cmd
    out("\033[?25l", end="")
    try:
        matrix_intro()
        screens = [checker, generator, vault_screen]
        while True:
            choice = menu("MAIN MENU", ["Check password strength",
                          "Generate a password", "Open my vault", "Exit"])
            if choice in (None, 3):
                break
            screens[choice]()
        out("\033[2J\033[H", end="")
        typed("  Stay safe. Goodbye!", 201, 0.04)
    except KeyboardInterrupt:
        out("\033[2J\033[H", end="")
    finally:
        out("\033[0m\033[?25h", end="")


if __name__ == "__main__":
    main()
