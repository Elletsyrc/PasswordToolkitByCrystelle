"""Password toolkit GUI. Run with: python main.py"""
import tkinter as tk
from tkinter import messagebox, ttk

from strength import analyze
from vault import Vault, generate_password

COLORS = {"Empty": "gray", "Weak": "#c0392b", "Fair": "#d35400",
          "Good": "#2471a3", "Strong": "#1e8449"}


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Password Toolkit")
        self.geometry("620x520")
        self.minsize(560, 480)
        self.vault = Vault()
        self.copied = None

        self.tabs = ttk.Notebook(self)
        self.tabs.pack(fill="both", expand=True, padx=8, pady=8)
        self._build_checker()
        self._build_generator()
        self._build_vault()
        self.protocol("WM_DELETE_WINDOW", self._close)

    def _tab(self, title):
        frame = ttk.Frame(self.tabs, padding=16)
        self.tabs.add(frame, text=title)
        return frame

    # ---------- Strength checker ----------
    def _build_checker(self):
        tab = self._tab("Strength checker")
        ttk.Label(tab, text="Password to check").pack(anchor="w")
        self.check_var = tk.StringVar()
        entry = ttk.Entry(tab, textvariable=self.check_var, show="•")
        entry.pack(fill="x", pady=4)
        self._show_toggle(tab, entry).pack(anchor="w")
        self.meter = ttk.Progressbar(tab, maximum=100)
        self.meter.pack(fill="x", pady=10)
        self.result = ttk.Label(tab, font=("TkDefaultFont", 14, "bold"))
        self.result.pack(anchor="w")
        self.tips = ttk.Label(tab, wraplength=540, justify="left")
        self.tips.pack(anchor="w", pady=10)
        self.check_var.trace_add("write", lambda *_: self._check())
        self._check()

    def _check(self):
        score, label, tips = analyze(self.check_var.get())
        self.meter["value"] = score
        self.result.config(text=f"{label} ({score}/100)", foreground=COLORS[label])
        self.tips.config(text="\n".join(f"• {t}" for t in tips))

    def _show_toggle(self, parent, entry):
        var = tk.BooleanVar()
        return ttk.Checkbutton(
            parent, text="Show password", variable=var,
            command=lambda: entry.config(show="" if var.get() else "•"))

    # ---------- Generator ----------
    def _build_generator(self):
        tab = self._tab("Generator")
        ttk.Label(tab, text="Length (12 to 64)").pack(anchor="w")
        self.length = tk.StringVar(value="20")
        ttk.Spinbox(tab, from_=12, to=64, textvariable=self.length,
                    width=6).pack(anchor="w", pady=4)
        self.options = {}
        for key, text in (("upper", "Uppercase letters"),
                          ("digits", "Numbers"), ("symbols", "Symbols")):
            self.options[key] = tk.BooleanVar(value=True)
            ttk.Checkbutton(tab, text=text,
                            variable=self.options[key]).pack(anchor="w")
        ttk.Button(tab, text="Generate password",
                   command=self._generate).pack(anchor="w", pady=10)
        self.generated = tk.StringVar()
        ttk.Entry(tab, textvariable=self.generated, state="readonly",
                  font=("Courier", 12)).pack(fill="x")
        row = ttk.Frame(tab)
        row.pack(anchor="w", pady=8)
        ttk.Button(row, text="Copy password",
                   command=lambda: self._copy(self.generated.get())).pack(side="left")
        ttk.Button(row, text="Use in vault",
                   command=self._use_generated).pack(side="left", padx=8)

    def _generate(self):
        try:
            length = int(self.length.get())
            if not 12 <= length <= 64:
                raise ValueError
        except ValueError:
            messagebox.showerror("Length", "Enter a number from 12 to 64.")
            return
        opts = {k: v.get() for k, v in self.options.items()}
        self.generated.set(generate_password(length, **opts))

    def _use_generated(self):
        if not self.generated.get():
            return
        self.fields["password"].set(self.generated.get())
        self.tabs.select(2)

    # ---------- Vault ----------
    def _build_vault(self):
        tab = self._tab("Vault")
        self.fields = {k: tk.StringVar() for k in ("site", "username", "password")}
        self.master_var = tk.StringVar()
        self.confirm_var = tk.StringVar()

        self.login = ttk.Frame(tab)
        self.heading = ttk.Label(self.login)
        self.heading.pack(anchor="w", pady=4)
        entry = ttk.Entry(self.login, textvariable=self.master_var, show="•")
        entry.pack(fill="x")
        entry.bind("<Return>", lambda _: self._unlock())
        self.confirm_box = ttk.Frame(self.login)
        ttk.Label(self.confirm_box, text="Confirm master password").pack(anchor="w")
        ttk.Entry(self.confirm_box, textvariable=self.confirm_var,
                  show="•").pack(fill="x")
        self.unlock_btn = ttk.Button(self.login, command=self._unlock)
        self.unlock_btn.pack(anchor="w", pady=10)

        self.panel = ttk.Frame(tab)
        self.tree = ttk.Treeview(self.panel, columns=("site", "username"),
                                 show="headings", height=8)
        self.tree.heading("site", text="Site")
        self.tree.heading("username", text="Username")
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self._select)
        form = ttk.Frame(self.panel)
        form.pack(fill="x", pady=8)
        form.columnconfigure(1, weight=1)
        for i, (key, var) in enumerate(self.fields.items()):
            ttk.Label(form, text=key.title()).grid(row=i, column=0, sticky="w", padx=4)
            e = ttk.Entry(form, textvariable=var,
                          show="•" if key == "password" else "")
            e.grid(row=i, column=1, sticky="ew", pady=2)
        self.password_entry = e
        self._show_toggle(form, e).grid(row=3, column=1, sticky="w")
        row = ttk.Frame(self.panel)
        row.pack(anchor="w")
        for text, cmd in (("Save entry", self._save), ("Delete entry", self._delete),
                          ("Copy password",
                           lambda: self._copy(self.fields["password"].get())),
                          ("Lock vault", self._lock)):
            ttk.Button(row, text=text, command=cmd).pack(side="left", padx=(0, 6))
        self._show_login()

    def _show_login(self):
        self.panel.pack_forget()
        self.login.pack(fill="x")
        new = not self.vault.exists()
        self.heading.config(text="Create a master password (10+ characters)"
                            if new else "Master password")
        self.unlock_btn.config(text="Create vault" if new else "Unlock vault")
        if new:
            self.confirm_box.pack(fill="x", pady=6, before=self.unlock_btn)
        else:
            self.confirm_box.pack_forget()

    def _unlock(self):
        master = self.master_var.get()
        try:
            if self.vault.exists():
                self.vault.unlock(master)
            else:
                if len(master) < 10 or analyze(master)[0] < 50:
                    raise ValueError("Choose a stronger master password "
                                     "(10+ characters).")
                if master != self.confirm_var.get():
                    raise ValueError("The two passwords do not match.")
                self.vault.create(master)
        except (ValueError, OSError) as err:
            messagebox.showerror("Vault", str(err))
            return
        self.master_var.set("")
        self.confirm_var.set("")
        self.login.pack_forget()
        self.panel.pack(fill="both", expand=True)
        self._refresh()

    def _refresh(self):
        self.tree.delete(*self.tree.get_children())
        for i, e in enumerate(self.vault.entries):
            self.tree.insert("", "end", iid=str(i), values=(e["site"], e["username"]))

    def _select(self, _):
        if self.tree.selection():
            entry = self.vault.entries[int(self.tree.selection()[0])]
            for key, var in self.fields.items():
                var.set(entry[key])

    def _save(self):
        values = {k: v.get() for k, v in self.fields.items()}
        if not values["site"].strip() or not values["password"]:
            messagebox.showwarning("Vault", "Enter a site and a password.")
            return
        try:
            self.vault.put(**values)
        except (ValueError, OSError) as err:
            messagebox.showerror("Vault", str(err))
            return
        self._refresh()

    def _delete(self):
        selected = self.tree.selection()
        if not selected or not messagebox.askyesno("Delete", "Delete this entry?"):
            return
        try:
            self.vault.delete(int(selected[0]))
        except (ValueError, OSError) as err:
            messagebox.showerror("Vault", str(err))
            return
        self._clear_fields()
        self._refresh()

    def _clear_fields(self):
        for var in self.fields.values():
            var.set("")

    def _lock(self):
        self.vault.lock()
        self._clear_fields()
        self.tree.delete(*self.tree.get_children())
        self._clear_clipboard()
        self._show_login()

    # ---------- Clipboard ----------
    def _copy(self, text):
        if not text:
            return
        self.clipboard_clear()
        self.clipboard_append(text)
        self.copied = text
        self.after(30000, lambda: self._clear_clipboard(text))
        messagebox.showinfo("Copied", "Password copied. It clears in 30 seconds.")

    def _clear_clipboard(self, only=None):
        if not self.copied or (only and only != self.copied):
            return
        try:
            if self.clipboard_get() == self.copied:
                self.clipboard_clear()
                self.clipboard_append("")
        except tk.TclError:
            pass
        self.copied = None

    def _close(self):
        self._clear_clipboard()
        self.destroy()


if __name__ == "__main__":
    App().mainloop()
