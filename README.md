![Password Toolkit](docs/banner.svg)

# Password Toolkit

A Python password strength checker, generator and encrypted manager with two interfaces: a desktop window (GUI) and an animated, colorful Command Prompt (CMD) version.

**Contents:** [How the code works](#how-the-code-works) | [Uses](#uses) | [Why it was made](#why-it-was-made) | [Screenshots](#screenshots) | [Setup](#setup) | [GUI guide](#gui-guide) | [CMD guide](#cmd-guide) | [Security](#security) | [Troubleshooting](#troubleshooting) | [Appreciation](#appreciation)

![Features](docs/features.svg)

## How the code works

![Code structure](docs/architecture.svg)

| File | What it does |
|---|---|
| `strength.py` | `analyze()` returns a score, a rating and suggestions. |
| `vault.py` | `generate_password()` creates passwords with `secrets`; the `Vault` class encrypts and saves entries. |
| `main.py` | The Tkinter window with three tabs. |
| `cli.py` | The CMD version: matrix intro, rainbow menus, live meter and countdown. |

### Strength scoring

![Strength ratings](docs/scoring.svg)

Passwords under 8 characters or with fewer than 5 different characters are capped at a Weak score. Very common passwords score 10 at most.

### Vault encryption

![Vault encryption](docs/encryption.svg)

Your master password is never saved. scrypt turns it and a random salt into a key, and Fernet encrypts your entries and detects tampering.

## Uses

- Test a password before you use it.
- Create a different random password for every account.
- Keep your logins in one encrypted file on your own computer.

## Why it was made

Weak and reused passwords put accounts at risk. This project makes good password habits easier and more fun, and is a hands-on way to learn Python, interface design and encryption.

## Screenshots

### GUI

![GUI strength checker](docs/gui.png)

### CMD

![CMD menu and strength meter](docs/cmd.png)

## Setup

1. Install Python 3.9 or newer. On Windows, get **Python Install Manager** from the Microsoft Store or [python.org](https://www.python.org/downloads/).
2. Download or clone this repository and open a terminal in its folder.
3. Install the library:

       py -m pip install -r requirements.txt

On macOS or Linux, the GUI also works inside a virtual environment:

    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    python3 main.py

## GUI guide

    py main.py

| Tab | Steps |
|---|---|
| Strength checker | Type a password and read the score and suggestions. |
| Generator | Set the length and character types, click **Generate password**, then **Copy password** or **Use in vault**. |
| Vault | Create a master password (10+ characters), then **Save entry**, **Copy password**, **Delete entry** or **Lock vault**. |

## CMD guide

For Windows only. Maximize the window first.

    py cli.py

| Key | Action |
|---|---|
| Up / Down | Move through a menu |
| Enter | Choose or confirm |
| Esc | Go back |
| Ctrl+C | Quit |

- **Check password strength:** the meter updates as you type.
- **Generate a password:** choose a length and whether to include symbols, then copy it if you like.
- **Open my vault:** browse, add, update or delete entries. A search option appears when you have more than 12.

Both versions share the same vault.

## Security

- The vault is `.password_vault.json` in your home folder. Back it up and never upload it.
- A forgotten master password cannot be recovered.
- Copied passwords are cleared after about 30 seconds while the app stays open. Clipboard history may keep a copy.
- There is no automatic lock. This is a learning project and has not been security audited.

## Troubleshooting

| Problem | Fix |
|---|---|
| `pip` is not recognized | Use `py -m pip` instead. |
| `Python was not found` | Install Python, reopen Command Prompt and use `py`. |
| `No module named 'cryptography'` | Run `py -m pip install -r requirements.txt`. |
| Tkinter is missing on Ubuntu | Run `sudo apt install python3-tk`. |

## Appreciation

To **Crystelle Villanueva**, the creator of this project: thank you for bringing the idea to life, working through the setup errors and making it colorful. Be proud of what you built, and keep creating.

## License

MIT. See [LICENSE](LICENSE).
