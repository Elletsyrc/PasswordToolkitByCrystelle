# Password Toolkit

A Python password strength checker, generator and encrypted manager, with two interfaces: a desktop window (GUI) and an animated, colorful Command Prompt (CMD) version.

## Screenshots

### GUI version

![GUI strength checker](docs/gui.png)

### CMD version

![CMD main menu and live strength checker](docs/cmd.png)

## How the code works

| File | What it does |
|---|---|
| `strength.py` | `analyze()` scores a password from 0 to 100 and returns a rating and suggestions. Length gives up to 60 points and variety up to 40. Common words, sequences, repeats and years lower the score. |
| `vault.py` | `generate_password()` builds random passwords with `secrets`. The `Vault` class turns your master password into a key with scrypt, then encrypts your entries with Fernet. |
| `main.py` | The GUI, built with Tkinter: tabs for the checker, generator and vault. |
| `cli.py` | The CMD interface: ANSI colors, matrix intro, animated menus and a live strength meter. |

`main.py` and `cli.py` both use `strength.py` and `vault.py`, so they score passwords the same way and share one vault.

## Uses

- Check how strong a password is and learn how to improve it.
- Create a different random password for each account.
- Keep your logins in one encrypted file on your own computer.

## Why it was made

Weak and reused passwords put accounts at risk. This project makes better password habits easier and more fun, and is a hands-on way to learn Python, interface design and encryption.

## Setup

You need Python 3.9 or newer. On Windows, install **Python Install Manager** from the Microsoft Store or [python.org](https://www.python.org/downloads/). Download or clone this repository, then open a terminal in its folder.

    py -m pip install -r requirements.txt

On macOS or Linux, use a virtual environment:

    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt

## Running the GUI version

    py main.py

On macOS or Linux, use `python3 main.py`. If Tkinter is missing on Ubuntu, run `sudo apt install python3-tk`.

1. **Strength checker:** type a password and read the suggestions.
2. **Generator:** choose the options, click **Generate password**, then copy it or click **Use in vault**.
3. **Vault:** create a master password (10+ characters), then save, copy or delete entries. Click **Lock vault** when done.

## Running the CMD version (Windows only)

    py cli.py

Maximize the window first. Use **Up/Down** and **Enter** to choose, **Esc** to go back and **Ctrl+C** to quit.

1. **Check password strength:** the meter updates as you type.
2. **Generate a password:** choose the length and symbols, then copy it if you like.
3. **Open my vault:** unlock it, then browse, add, update or delete entries.

## Security notes

- The vault is saved as `.password_vault.json` in your home folder, outside the repository. Back it up and never upload it.
- A forgotten master password cannot be recovered.
- Copied passwords are cleared after about 30 seconds while the app stays open. Clipboard history may keep a copy.
- There is no automatic lock. This is a learning project and has not been security audited.

## Appreciation

To **Crystelle Villanueva**, the creator of this project: thank you for bringing the idea to life, pushing through the setup errors and asking for something more colorful. Be proud of what you built, and keep creating.

## License

MIT. See `LICENSE`.
