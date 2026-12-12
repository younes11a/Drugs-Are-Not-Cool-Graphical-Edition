# DRUGS ARE NOT COOL - Graphical Edition (tkinter, no installs needed)
# By: Don'tDoDrugs.com | Developers: Wahbi Bakbak, Younes Alaska
import tkinter as tk
from tkinter import simpledialog
import random, json, os
try:  # sharp text on high-DPI Windows screens
    import ctypes
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    pass
SC = 1.0
GHOST = ("Back", "Leave", "Return", "Shutdown", "Exit")
PATH = {"base": "BASE", "city": "BASE  >  CITY", "street": "BASE  >  CITY  >  STREET", "supplier": "BASE  >  CITY  >  SUPPLIER",
        "market": "BASE  >  CITY  >  BLACK MARKET", "upgrades": "BASE  >  CITY  >  UPGRADES", "computer": "BASE  >  COMPUTER",
        "emails": "BASE  >  COMPUTER  >  EMAILS", "store": "BASE  >  COMPUTER  >  DRUGZON", "station": "BASE  >  DRUG STATION",
        "objectives": "BASE  >  OBJECTIVES", "jail": "PRISON"}

BG, PANEL, GOLD, TXT = "#111827", "#1f2937", "#fbbf24", "#e5e7eb"
DCOL = {"Weed": "#4ade80", "Meth": "#60a5fa", "Cocaine": "#f1f5f9"}
DRUGS = {
    "Weed":    dict(lvl=1, seed="Weed Seeds",       sp=(5, 12),  sell=(30, 50),   st="Grow Room", rec=False, bonus=1.0),
    "Meth":    dict(lvl=3, seed="Meth Ingredients", sp=(15, 25), sell=(60, 90),   st="Lab",       rec=False, bonus=1.15),
    "Cocaine": dict(lvl=5, seed="Coca Seeds",       sp=(30, 50), sell=(100, 150), st="Grow Room", rec=True,  bonus=1.3),
}
TERR = {"Downtown": 25, "Suburbs": 10, "Industrial": 18}
CUSTOMERS = ["Tom", "Jeff", "Jose", "El Chapo", "Mike", "Ali", "Viktor", "Sam", "Carlos", "Jamal"]
DIFF = {"Easy": (150, 1.08, 0.85), "Normal": (100, 1.0, 1.0), "Hard": (80, 0.95, 1.2)}  # money, price, risk
OBJ = [  # key, title, test, reward $, reward xp
    ("cash", "Earn $250 in sales", lambda g: g["total"] >= 250, 100, 50),
    ("rep", "Reach 10 reputation", lambda g: g["rep"] >= 10, 150, 60),
    ("meth", "Unlock Meth (Level 3)", lambda g: g["lvl"] >= 3, 200, 75),
    ("weed", "Hold 20 Weed", lambda g: g["drugs"]["Weed"] >= 20, 250, 100),
]


def mix(a, b, t):
    A = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    B = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(int(x + (y - x) * t) for x, y in zip(A, B))


def rrect(c, x1, y1, x2, y2, r, **kw):
    p = [x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r, x2, y2, x2 - r, y2, x1 + r, y2, x1, y2, x1, y2 - r, x1, y1 + r, x1, y1]
    return c.create_polygon(p, smooth=True, **kw)


class Btn(tk.Canvas):
    """Rounded button: drop shadow, hover lift + glow, press effect, icon, subtitle, disabled state."""
    def __init__(s, parent, text, cmd, col="#374151", w=360, h=48, sub="", icon="", key=""):
        k = SC
        w, h = int(w * k), int(h * k)
        super().__init__(parent, width=w, height=h + int(6 * k), bg=parent["bg"], highlightthickness=0)
        s.cmd, s.col, s.p, s.tp, s.w, s.h, s._run = cmd, col, 0.0, 0.0, w, h, False
        on = cmd is not None
        rrect(s, 2 * k, 5 * k, w - 2 * k, h + 3 * k, 10 * k, fill="#0b1220", outline="")
        s.body = rrect(s, 2 * k, 2 * k, w - 2 * k, h, 10 * k, fill=col if on else "#1f2937", outline="#4b5563", tags="mv")
        fg, x0 = ("white" if on else "#6b7280"), 18 * k
        if icon:
            s.create_text(32 * k, h / 2 + k, text=icon, font=("Segoe UI Emoji", 16), fill=fg, tags="mv")
            x0 = 60 * k
        s.create_text(x0, h / 2 - (8 * k if sub else 0) + k, text=text, anchor="w", font=("Segoe UI", 11, "bold"), fill=fg, tags="mv")
        if sub:
            s.create_text(x0, h / 2 + 10 * k, text=sub, anchor="w", font=("Segoe UI", 9), fill="#cbd5e1" if on else "#4b5563", tags="mv")
        if key:
            s.create_text(w - 16 * k, 15 * k, text=key, font=("Segoe UI", 8, "bold"), fill="#9ca3af", tags="mv")
        if on:
            s.config(cursor="hand2")
            s.bind("<Enter>", lambda e: s.to(1))
            s.bind("<Leave>", lambda e: s.to(0))
            s.bind("<ButtonPress-1>", lambda e: s.move("mv", 0, 2 * k))
            s.bind("<ButtonRelease-1>", s.release)

    def to(s, t):
        s.tp = t
        if not s._run:
            s._run = True
            s._step()

    def _step(s):
        try:
            n = s.p + (s.tp - s.p) * 0.5
            if abs(s.tp - n) < 0.03:
                n = s.tp
            s.move("mv", 0, -2 * SC * (n - s.p))
            s.p = n
            s.itemconfig(s.body, fill=mix(s.col, "#ffffff", 0.16 * n), outline=mix("#4b5563", GOLD, n))
            if n != s.tp:
                s.after(16, s._step)
            else:
                s._run = False
        except tk.TclError:
            pass

    def release(s, e):
        s.move("mv", 0, -2 * SC)
        if 0 <= e.x <= s.w and 0 <= e.y <= s.h:
            s.cmd()


class App:
    def __init__(s):
        global SC
        s.root = tk.Tk()
        SC = max(1.0, s.root.winfo_fpixels("1i") / 96)
        s.root.tk.call("tk", "scaling", s.root.winfo_fpixels("1i") / 72)
        s.bv = {}
        s.root.title("Drugs Are Not Cool")
        s.root.geometry(f"{int(1120*SC)}x{int(740*SC)}")
        s.root.configure(bg=BG)
        s.g, s.deal, s.cur = None, None, s.menu
        s.banner = tk.Canvas(s.root, height=int(90*SC), bg="#0b1220", highlightthickness=0)
        s.banner.pack(fill="x")
        s.draw_banner()
        tk.Label(s.root, text="1-9: Select    Esc: Base    Ctrl+S: Save    F1: Help    |    Don'tDoDrugs.com", bg="#0b1220", fg="#6b7280",
                 font=("Segoe UI", 9), anchor="w", padx=8).pack(side="bottom", fill="x")
        body = tk.Frame(s.root, bg=BG)
        body.pack(fill="both", expand=True)
        s.left = tk.Frame(body, bg=PANEL, width=int(236*SC))
        s.left.pack(side="left", fill="y", padx=6, pady=6)
        s.left.pack_propagate(False)
        s.center = tk.Frame(body, bg=BG)
        s.center.pack(side="left", fill="both", expand=True)
        lf = tk.Frame(body, bg=PANEL)
        lf.pack(side="right", fill="y", padx=6, pady=6)
        tk.Label(lf, text="EVENT LOG", font=("Segoe UI", 9, "bold"), fg=GOLD, bg=PANEL).pack(anchor="w", padx=10, pady=(8, 2))
        s.log = tk.Text(lf, width=32, bg=PANEL, fg=TXT, state="disabled", wrap="word", relief="flat", font=("Consolas", 10), padx=8)
        s.log.pack(fill="y", expand=True)
        s.log.tag_configure("good", foreground="#4ade80")
        s.log.tag_configure("bad", foreground="#f87171")
        s.menubar()
        s.go(s.menu)

    # ---------- helpers ----------
    def draw_banner(s):
        c = s.banner
        c.create_oval(900, 12, 935, 47, fill="#fde68a", outline="")
        x = 0
        while x < 1800:
            w, h = random.randint(30, 70), random.randint(25, 75)
            c.create_rectangle(x, 90 - h, x + w, 90, fill="#1e293b", outline="")
            for wx in range(x + 6, x + w - 6, 12):
                for wy in range(90 - h + 6, 84, 14):
                    if random.random() < 0.4:
                        c.create_rectangle(wx, wy, wx + 5, wy + 7, fill="#fbbf24", outline="")
            x += w + 4
        s.stars = [c.create_oval(x, y, x + 2, y + 2, fill="#64748b", outline="")
                   for x, y in ((random.randint(0, 1800), random.randint(2, 50)) for _ in range(45))]
        s.cloud = c.create_oval(100, 10, 190, 30, fill="#243247", outline="")
        c.create_text(22, 24, anchor="w", text="DRUGS ARE NOT COOL", fill="#78350f", font=("Impact", 24))
        c.create_text(20, 22, anchor="w", text="DRUGS ARE NOT COOL", fill=GOLD, font=("Impact", 24))
        c.create_text(22, 52, anchor="w", text="a Don'tDoDrugs.com satire", fill="#94a3b8", font=("Segoe UI", 9, "italic"))
        c.scale("all", 0, 0, SC, SC)
        s.tick()

    def tick(s):
        c = s.banner
        for i in s.stars:
            if random.random() < 0.15:
                c.itemconfig(i, fill=random.choice(["#fde68a", "#64748b", "#e2e8f0"]))
        c.move(s.cloud, 1, 0)
        if c.coords(s.cloud)[0] > 1800 * SC:
            c.move(s.cloud, -1900 * SC, 0)
        s.root.after(250, s.tick)

    def toast(s, t):
        l = tk.Label(s.root, text=t, bg=GOLD, fg="#111827", font=("Segoe UI", 13, "bold"), padx=18, pady=8)
        def slide(i=0):
            if not l.winfo_exists():
                return
            l.place(relx=0.5, y=int((-30 + 14 * min(i + 1, 10)) * SC), anchor="n")
            if i < 10:
                s.root.after(18, lambda: slide(i + 1))
        slide()
        s.root.after(2200, lambda: l.winfo_exists() and l.destroy())

    def hotkey(s, e):
        if e.char and e.char in "123456789" and int(e.char) <= len(s.hot):
            s.hot[int(e.char) - 1]()

    def sync_menus(s):
        st = "normal" if s.g else "disabled"
        try:
            for i in (2, 4):
                s.fm.entryconfig(i, state=st)
            for i in (0, 1, 2, 3, 4, 6):
                s.gm.entryconfig(i, state=st)
        except tk.TclError:
            pass

    def nav(s, fn):
        s.go(fn) if s.g else s.msg("Start a game first.")

    def quick_save(s):
        if s.g:
            s.save()
            s.toast("Game saved")

    def menubar(s):
        mb = tk.Menu(s.root)
        f = tk.Menu(mb, tearoff=0)
        f.add_command(label="New Game", command=lambda: s.go(s.diff_menu))
        f.add_command(label="Load Game", command=lambda: s.go(s.load_menu))
        f.add_command(label="Save", accelerator="Ctrl+S", command=s.quick_save)
        f.add_separator()
        f.add_command(label="Main Menu", command=lambda: (s.g and s.save(True), s.go(s.menu)))
        f.add_command(label="Exit", command=s.root.destroy)
        mb.add_cascade(label="File", menu=f)
        g = tk.Menu(mb, tearoff=0)
        for lbl, fn in (("Base", s.base), ("Computer", s.computer), ("City", s.city),
                        ("Drug Station", s.station), ("Objectives", s.objectives)):
            g.add_command(label=lbl, command=lambda fn=fn: s.nav(fn))
        g.add_separator()
        g.add_command(label="Sleep", command=lambda: s.g and s.sleep())
        mb.add_cascade(label="Game", menu=g)
        h = tk.Menu(mb, tearoff=0)
        h.add_command(label="How to Play", accelerator="F1", command=lambda: s.go(s.how))
        h.add_command(label="Credits", command=lambda: s.go(s.credits))
        mb.add_cascade(label="Help", menu=h)
        s.root.config(menu=mb)
        s.root.bind("<Control-s>", lambda e: s.quick_save())
        s.root.bind("<Escape>", lambda e: s.go(s.base if s.g else s.menu))
        s.root.bind("<F1>", lambda e: s.go(s.how))
        s.root.bind("<Key>", s.hotkey)
        s.root.report_callback_exception = lambda t, v, tb: s.msg(f"Error: {v}")
        s.fm, s.gm = f, g

    def section(s, t):
        f = tk.Frame(s.center, bg=BG)
        f.pack(pady=(12, 2))
        tk.Frame(f, bg="#374151", height=1, width=int(70 * SC)).pack(side="left")
        tk.Label(f, text=t, font=("Segoe UI", 8, "bold"), fg="#9ca3af", bg=BG).pack(side="left", padx=8)
        tk.Frame(f, bg="#374151", height=1, width=int(70 * SC)).pack(side="left")

    def tiles(s, items, cols=2):
        f = tk.Frame(s.center, bg=BG)
        f.pack(pady=2)
        for i, (ic, t, sub, cmd, col) in enumerate(items):
            Btn(f, t, cmd, col, 196, 62, sub, ic, s.reg(cmd)).grid(row=i // cols, column=i % cols, padx=4, pady=2)

    def float(s, t, col="#4ade80"):
        l = tk.Label(s.root, text=t, font=("Segoe UI", 22, "bold"), fg=col, bg=BG)
        l.place(relx=0.5, rely=0.55, anchor="center")
        def st(i=0):
            if not l.winfo_exists():
                return
            if i >= 24:
                return l.destroy()
            l.config(fg=mix(col, BG, i / 24))
            l.place_configure(rely=0.55 - i * 0.006)
            s.root.after(30, lambda: st(i + 1))
        st()

    def flash(s, col):
        s.banner.config(bg=col)
        s.root.after(260, lambda: s.banner.config(bg="#0b1220"))

    def bar(s, key, label, val, mx, col, right=""):
        f = tk.Frame(s.left, bg=PANEL)
        f.pack(fill="x", padx=12, pady=(10, 0))
        tk.Label(f, text=label, font=("Segoe UI", 8, "bold"), fg="#9ca3af", bg=PANEL).pack(side="left")
        tk.Label(f, text=right, font=("Segoe UI", 8), fg=TXT, bg=PANEL).pack(side="right")
        w, h = int(190 * SC), int(10 * SC)
        c = tk.Canvas(s.left, width=w, height=h, bg=PANEL, highlightthickness=0)
        c.pack(padx=12, anchor="w")
        rrect(c, 0, 0, w, h, h / 2, fill="#374151", outline="")
        a, b = s.bv.get(key, 0), min(val, mx) / mx
        s.bv[key] = b
        def st(i=1):
            if not c.winfo_exists():
                return
            x = a + (b - a) * min(1, i / 10)
            c.delete("fill")
            if x > 0:
                rrect(c, 0, 0, max(h, w * x), h, h / 2, fill=col, outline="", tags="fill")
            if i < 10:
                s.root.after(20, lambda: st(i + 1))
        st()

    def msg(s, t):
        s.log.config(state="normal")
        good = any(k in t for k in ("Sold", "LEVEL", "DONE", "UNLOCK", "ought", "produced", "agrees", "saved"))
        bad = any(k in t for k in ("RAID", "scam", "Police", "fine", "refuses", "storms", "Not enough", "dropped"))
        s.log.insert("end", "> " + t + "\n", "good" if good else "bad" if bad else "")
        s.log.see("end")
        s.log.config(state="disabled")

    def title(s, t):
        tk.Label(s.center, text=PATH.get(s.cur.__name__, ""), font=("Segoe UI", 8, "bold"), fg="#6b7280", bg=BG).pack(pady=(10, 0))
        tk.Label(s.center, text=t, font=("Segoe UI", 18, "bold"), fg=GOLD, bg=BG).pack(pady=(2, 2))
        ln = tk.Canvas(s.center, width=int(260 * SC), height=int(4 * SC), bg=BG, highlightthickness=0)
        ln.create_rectangle(0, SC, int(260 * SC), 3 * SC, fill="#b45309", outline="")
        ln.pack(pady=(0, 8))

    def info(s, t):
        tk.Label(s.center, text=t, fg=TXT, bg=BG, font=("Segoe UI", 11), wraplength=460, justify="center").pack(pady=2)

    def reg(s, cmd):
        if cmd is None:
            return ""
        s.hot.append(cmd)
        return str(len(s.hot)) if len(s.hot) <= 9 else ""

    def btn(s, t, cmd, col="#374151", sub="", icon=""):
        w, h = 360, 48
        if t in GHOST and col == "#374151":
            col, w, h = "#1f2937", 200, 40
        Btn(s.center, t, cmd, col, w, h, sub, icon, s.reg(cmd)).pack(pady=2)

    def go(s, fn=None):
        s.cur = fn or s.cur
        if s.cur != s.emails:  # drop any half-finished deal so screens never reuse stale data
            s.deal = None
        s.hot = []
        for w in s.center.winfo_children():
            w.destroy()
        if s.g:
            s.check_obj()
            if s.g["jail"] and s.cur not in (s.jail, s.objectives):
                s.cur = s.jail
        s.cur()
        s.stats()
        s.sync_menus()

    def bar(s, parent, val, mx, col):
        c = tk.Canvas(parent, width=180, height=12, bg="#374151", highlightthickness=0)
        c.create_rectangle(0, 0, 180 * min(val, mx) / mx, 12, fill=col, outline="")
        c.pack(pady=(0, 6))

    def stats(s):
        for w in s.left.winfo_children():
            w.destroy()
        g = s.g
        if not g:
            return
        def L(t, f=("Segoe UI", 10), c=TXT):
            tk.Label(s.left, text=t, font=f, fg=c, bg=PANEL, anchor="w").pack(fill="x", padx=12)
        L(g["org"], ("Segoe UI", 14, "bold"), GOLD)
        L(f"Day {g['day']}   |   {g['diff']}", c="#9ca3af")
        L(f"${g['money']:,}", ("Segoe UI", 24, "bold"), "#34d399")
        L("CASH", ("Segoe UI", 8, "bold"), "#6b7280")
        s.bar("xp", f"LEVEL {g['lvl']}", g["xp"], g["xpn"], "#60a5fa", f"{g['xp']}/{g['xpn']} XP")
        r = g["risk"]
        s.bar("risk", "HEAT", r, 100, "#34d399" if r < 50 else "#f59e0b" if r < 80 else "#ef4444",
              "SAFE" if r < 50 else "WARM" if r < 80 else "DANGER")
        row = tk.Frame(s.left, bg=PANEL)
        row.pack(fill="x", padx=12, pady=(14, 0))
        for i, (k, v) in enumerate((("REP", g["rep"]), ("CREW", g["workers"]), ("SOLUTION", g["sol"]))):
            c = tk.Frame(row, bg=PANEL)
            c.grid(row=0, column=i, padx=(0, 14))
            tk.Label(c, text=str(v), font=("Segoe UI", 15, "bold"), fg=TXT, bg=PANEL).pack()
            tk.Label(c, text=k, font=("Segoe UI", 7, "bold"), fg="#6b7280", bg=PANEL).pack()
        t = tk.Frame(s.left, bg=PANEL)
        t.pack(fill="x", padx=12, pady=(16, 0))
        for j, h in enumerate(("DRUG", "STOCK", "SEEDS")):
            tk.Label(t, text=h, font=("Segoe UI", 8, "bold"), fg="#6b7280", bg=PANEL).grid(row=0, column=j, sticky="w", padx=(0, 12))
        for i, d in enumerate(DRUGS, 1):
            ok = s.unlocked(d)
            vals = (d, g["drugs"][d], g["seeds"][d]) if ok else (d, f"Lv {DRUGS[d]['lvl']}", "locked")
            for j, v in enumerate(vals):
                col = "#6b7280" if not ok else DCOL[d] if j == 0 else TXT
                tk.Label(t, text=str(v), font=("Segoe UI", 10, "bold" if j == 0 else "normal"), fg=col, bg=PANEL).grid(row=i, column=j, sticky="w", padx=(0, 12), pady=1)
        if g["jail"]:
            L(f"\nIN JAIL - {g['jail']} days", ("Segoe UI", 11, "bold"), "#ef4444")

    # ---------- game rules ----------
    def addrisk(s, n):
        s.g["risk"] += int(n * DIFF[s.g["diff"]][2])

    def add_xp(s, n):
        g = s.g
        g["xp"] += n
        s.msg(f"+{n} XP")
        while g["xp"] >= g["xpn"]:
            g["xp"] -= g["xpn"]
            g["lvl"] += 1
            g["xpn"] += 50
            g["rep"] += 5
            s.msg(f"LEVEL UP! You are Level {g['lvl']} (+5 rep)")
            s.toast(f"LEVEL UP!  Level {g['lvl']}")
            s.flash("#78350f")
            for d, c in DRUGS.items():
                if c["lvl"] == g["lvl"]:
                    s.msg(f"NEW DRUG UNLOCKED: {d}!")

    def check_obj(s):
        g = s.g
        for key, title, test, money, xp in OBJ:
            if key not in g["obj"] and test(g):
                g["obj"].append(key)
                g["money"] += money
                s.msg(f"OBJECTIVE DONE: {title} (+${money})")
                s.toast("Objective complete!")
                s.add_xp(xp)

    def price(s, d, n, mult=1.0):
        g = s.g
        base = random.randint(*DRUGS[d]["sell"])
        return int(base * (1 + 0.1 * (n - 1)) * mult * (1 + g["rep"] * 0.02) * DRUGS[d]["bonus"] * DIFF[g["diff"]][1])

    def unlocked(s, d):
        return s.g["lvl"] >= DRUGS[d]["lvl"]

    def avail(s, d):
        c, g = DRUGS[d], s.g
        return s.unlocked(d) and g["st"][c["st"]] and (not c["rec"] or g["rec"][d])

    def sell(s, d, n, price, xp, rep):
        g = s.g
        n = min(n, g["drugs"][d])
        if n <= 0:
            s.msg(f"You don't have any {d}!")
            return 0
        g["drugs"][d] -= n
        g["money"] += price * n
        g["total"] += price * n
        g["rep"] += rep * n
        s.msg(f"Sold {n} {d} for ${price * n}")
        s.float(f"+${price * n}")
        s.add_xp(xp * n)
        return n

    def arrest(s):
        g = s.g
        if g["risk"] >= 100 and not g["jail"]:
            g["jail"] = random.randint(2, 5)
            lost = int(g["money"] * 0.3)
            g["money"] -= lost
            for _ in range(3):
                have = [d for d in DRUGS if g["drugs"][d] > 0]
                if have:
                    g["drugs"][random.choice(have)] -= 1
            g["risk"] = 0
            s.msg(f"POLICE RAID! Arrested for {g['jail']} days. Lost ${lost}.")
            s.flash("#7f1d1d")
            s.toast("BUSTED!")

    def ask(s, text):
        return simpledialog.askinteger("Amount", text, minvalue=1, parent=s.root)

    def save(s, quiet=False):
        os.makedirs("saves", exist_ok=True)
        name = "".join(c for c in s.g["org"] if c.isalnum() or c in "-_") or "save"
        with open(f"saves/save_{name}.json", "w") as f:
            json.dump(s.g, f)
        if not quiet:
            s.msg("Game saved.")

    # ---------- menus ----------
    def menu(s):
        s.g = None
        tk.Label(s.center, text="DRUGS ARE NOT COOL", font=("Impact", 36), fg=GOLD, bg=BG).pack(pady=(28, 0))
        s.info("A satire sim: crime doesn't pay.")
        tk.Label(s.center, text="Graphical Edition", font=("Segoe UI", 9, "italic"), fg="#6b7280", bg=BG).pack(pady=(0, 18))
        s.btn("Start Game", s.new_game_menu, "#047857")
        s.btn("Load Game", lambda: s.go(s.load_menu))
        s.btn("How to Play", lambda: s.go(s.how))
        s.btn("Credits", lambda: s.go(s.credits))
        s.btn("Exit", s.root.destroy, "#991b1b")

    def new_game_menu(s):
        s.go(s.diff_menu)

    def diff_menu(s):
        s.title("SELECT DIFFICULTY")
        for k, (m, p, r) in DIFF.items():
            s.btn(f"{k}  (start ${m})", lambda k=k: s.start(k))
        s.btn("Back", lambda: s.go(s.menu))

    def start(s, diff):
        org = simpledialog.askstring("Organization", "Enter your organization name:", parent=s.root)
        if not org:
            return
        s.g = dict(org=org, diff=diff, day=1, money=DIFF[diff][0], drugs={k: 0 for k in DRUGS}, seeds={k: 0 for k in DRUGS},
                   sol=0, risk=0, rep=0, lvl=1, xp=0, xpn=100, workers=0, maxp=5, jail=0, total=0,
                   st={"Grow Room": True, "Lab": False}, rec={k: False for k in DRUGS},
                   up={"Safe House": False, "Police Bribe": False, "Chemist": False},
                   obj=[], sup=False, jf=[], cust=random.sample(CUSTOMERS, random.randint(3, 5)))
        s.msg("Uncle Bob gives you his old garage as a base.")
        s.msg("Meth unlocks at Level 3, Cocaine at Level 5.")
        s.save(True)
        s.go(s.base)

    def load_menu(s):
        s.title("LOAD GAME")
        files = sorted(f for f in os.listdir("saves") if f.endswith(".json")) if os.path.isdir("saves") else []
        if not files:
            s.info("No save files found.")
        for f in files:
            s.btn(f[5:-5], lambda f=f: s.load(f))
        s.btn("Back", lambda: s.go(s.menu))

    def load(s, f):
        with open("saves/" + f) as fh:
            s.g = json.load(fh)
        s.msg("Save loaded: " + s.g["org"])
        s.go(s.base)

    def how(s):
        s.title("HOW TO PLAY")
        s.info("Buy seeds + growing solution on the computer or from the supplier, make drugs at the Drug Station, "
               "then sell by email or on the street. Sales raise risk; at 100% you get raided. Sleep lowers risk. "
               "Level up to unlock Meth (needs Lab) and Cocaine (needs recipe). Hire workers and buy upgrades.")
        s.btn("Back", lambda: s.go(s.base if s.g else s.menu))

    def credits(s):
        s.title("CREDITS")
        s.info("All rights reserved to Don'tDoDrugs.com (DDD.com)\nDevelopers: Wahbi Bakbak and Younes Alaska")
        s.btn("Back", lambda: s.go(s.base if s.g else s.menu))

    # ---------- base ----------
    def base(s):
        g = s.g
        s.title("Uncle Bob's Garage")
        s.section("OPERATIONS")
        s.tiles([("\U0001F4BB", "Computer", f"{len(g['cust'])} customers waiting", lambda: s.go(s.computer), "#1d4ed8"),
                 ("\U0001F33F", "Drug Station", "Produce stock", lambda: s.go(s.station), "#047857"),
                 ("\U0001F306", "The City", "Deal, buy, upgrade", lambda: s.go(s.city), "#6d28d9"),
                 ("\U0001F634", "Sleep", f"End day {g['day']}", s.sleep, "#475569")])
        s.section("MANAGE")
        s.tiles([("\U0001F3AF", "Objectives", f"{len(g['obj'])}/{len(OBJ)} complete", lambda: s.go(s.objectives), "#b45309"),
                 ("\U0001F4BE", "Save Game", "Ctrl+S", s.quick_save, "#0f766e")])
        s.section("SESSION")
        s.btn("Quit to Main Menu", lambda: (s.save(True), s.go(s.menu)), "#7f1d1d")

    def objectives(s):
        s.title("OBJECTIVES")
        for key, title, test, money, xp in OBJ:
            s.info(("[DONE] " if key in s.g["obj"] else "[    ] ") + f"{title}  (+${money}, +{xp} XP)")
        s.btn("Back", lambda: s.go(s.base))

    def sleep(s):
        g = s.g
        g["day"] += 1
        g["sup"], g["jf"] = False, []
        if g["jail"]:
            g["jail"] -= 1
            s.msg("You are in jail." if g["jail"] else "You were released from jail.")
        else:
            g["risk"] = max(0, g["risk"] - 20)
            s.work()
            s.arrest()
        g["cust"] = random.sample(CUSTOMERS, random.randint(3, 5))
        s.save(True)
        s.msg(f"Day {g['day']} begins.")
        s.go(s.base)

    def work(s):
        g, out = s.g, {}
        for _ in range(g["workers"]):
            ok = [d for d in DRUGS if s.avail(d) and g["seeds"][d] > 0 and g["sol"] > 0]
            if not ok:
                break
            d = random.choice(ok)
            g["seeds"][d] -= 1
            g["sol"] -= 1
            n = 2 if g["up"]["Chemist"] else 1
            g["drugs"][d] += n
            out[d] = out.get(d, 0) + n
        if out:
            s.msg("Workers produced: " + ", ".join(f"{k} {v}" for k, v in out.items()))

    # ---------- jail ----------
    def jail(s):
        g = s.g
        s.title(f"JAIL - {g['jail']} days left")
        if "t" not in g["jf"]:
            s.btn("Train (reduce risk)", lambda: s.jail_do("t"))
        if "r" not in g["jf"]:
            s.btn("Build Reputation", lambda: s.jail_do("r"))
        if "l" not in g["jf"]:
            s.btn("Call Lawyer ($100)", lambda: s.jail_do("l"))
        s.btn("Sleep", s.sleep)

    def jail_do(s, k):
        g = s.g
        if k == "l":
            if g["money"] < 100:
                return s.msg("Not enough money.")
            g["money"] -= 100
            g["jail"] = max(0, g["jail"] - random.randint(1, 2))
            s.msg("Lawyer shortened your sentence.")
        elif k == "t":
            g["risk"] = max(0, g["risk"] - random.randint(5, 15))
            s.msg("You trained in the yard.")
        else:
            n = random.randint(1, 5)
            g["rep"] += n
            s.msg(f"+{n} reputation in prison.")
        g["jf"].append(k)
        s.go()

    # ---------- station ----------
    def station(s):
        g = s.g
        s.title("DRUG STATION")
        s.info(f"Max production per visit: {g['maxp']}")
        shown = False
        for d in DRUGS:
            if s.avail(d):
                shown = True
                s.btn(f"Make {d}", lambda d=d: s.make(d))
        if not shown:
            s.info("You don't have the required station or recipe!")
        s.btn("Back", lambda: s.go(s.base))

    def make(s, d):
        g = s.g
        n = s.ask(f"How many {d} to make? (max {g['maxp']})")
        if not n:
            return
        if n > g["maxp"]:
            return s.msg(f"You can only produce {g['maxp']} at once.")
        if g["seeds"][d] < n or g["sol"] < n:
            return s.msg("Not enough materials.")
        g["seeds"][d] -= n
        g["sol"] -= n
        out = n * (2 if g["up"]["Chemist"] else 1)
        g["drugs"][d] += out
        s.msg(f"You produced {out} {d}.")
        s.go()

    # ---------- computer ----------
    def computer(s):
        s.title("DESKTOP")
        s.section("APPS")
        s.tiles([("\U0001F4E7", "Emails", f"{len(s.g['cust'])} waiting", lambda: s.go(s.emails), "#1d4ed8"),
                 ("\U0001F6D2", "Drugzon", "Seeds & solution", lambda: s.go(s.store), "#b45309")])
        s.btn("Shutdown", lambda: s.go(s.base))

    def store(s):
        g = s.g
        s.title("DRUGZON")
        for d, c in DRUGS.items():
            if s.avail(d):
                p = random.randint(*c["sp"])
                s.btn(f"{c['seed']}  (${p} each)", lambda d=d, p=p: s.buy_seed(d, p))
        s.btn("Growing Solution ($15 each)", lambda: s.buy_sol())
        s.btn("Back", lambda: s.go(s.computer))

    def buy_seed(s, d, p):
        n = s.ask(f"How many {DRUGS[d]['seed']}?")
        if n and s.g["money"] >= n * p:
            s.g["money"] -= n * p
            s.g["seeds"][d] += n
            s.msg(f"Bought {n} {DRUGS[d]['seed']} for ${n * p}.")
        elif n:
            s.msg("Not enough money.")
        s.go()

    def buy_sol(s):
        n = s.ask("How many growing solutions?")
        if n and s.g["money"] >= n * 15:
            s.g["money"] -= n * 15
            s.g["sol"] += n
            s.msg(f"Bought {n} growing solution.")
        elif n:
            s.msg("Not enough money.")
        s.go()

    def emails(s):
        g = s.g
        if not s.deal:
            have = [d for d in DRUGS if s.unlocked(d) and g["drugs"][d] > 0]
            s.title("INBOX")
            if not g["cust"]:
                s.info("No more customers today.")
                return s.btn("Back", lambda: s.go(s.computer))
            if not have:
                s.info("You have no drugs to sell!")
                return s.btn("Back", lambda: s.go(s.computer))
            d, n = random.choice(have), random.randint(1, min(g["lvl"], 10))
            p = s.price(d, n)
            s.deal = dict(who=g["cust"].pop(), d=d, n=n, p=p, cap=int(p * 1.6), pat=3)
        D = s.deal
        s.title("NEW EMAIL")
        s.info(f"From: {D['who']}\nSubject: Need {D['d']}\nI need {D['n']} {D['d']}. Will pay ${D['p']} each.")
        s.info("Patience: " + "*" * D["pat"])
        s.btn("Send", lambda: s.email_send())
        s.btn("Haggle (+12%)", lambda: s.haggle())
        s.btn("Next Email", lambda: (setattr(s, "deal", None), s.go()))
        s.btn("Back", lambda: (setattr(s, "deal", None), s.go(s.computer)))

    def email_send(s):
        D = s.deal
        s.deal = None
        if s.g["drugs"][D["d"]] < D["n"]:
            s.msg(f"Not enough {D['d']}! Need {D['n']}.")
        else:
            s.sell(D["d"], D["n"], D["p"], 20, 2)
        s.go()

    def haggle(s):
        D, g = s.deal, s.g
        chance = 0.6 + min(g["rep"], 50) * 0.004 if D["p"] < D["cap"] else 0.05
        if random.random() < chance:
            D["p"] = min(int(D["p"] * 1.12) + 1, D["cap"])
            s.msg(f"{D['who']} agrees to ${D['p']} each.")
        else:
            D["pat"] -= 1
            s.msg(f"{D['who']} refuses to pay more.")
            if D["pat"] <= 0:
                s.msg(f"{D['who']} storms off. Deal's off!")
                s.deal = None
        s.go()

    # ---------- city ----------
    def city(s):
        s.title("THE CITY")
        s.section("TRADE")
        s.tiles([("\U0001F4B5", "Street Deal", "Sell for cash", lambda: s.go(s.street), "#047857"),
                 ("\U0001F4E6", "Supplier", "Buy seeds (1x/day)", lambda: s.go(s.supplier), "#1d4ed8"),
                 ("\U0001F576", "Black Market", "Rep 20+ / stations", lambda: s.go(s.market), "#6d28d9"),
                 ("\U0001F527", "Upgrades", "Permanent perks", lambda: s.go(s.upgrades), "#b45309")])
        s.section("CREW")
        s.tiles([("\U0001F477", "Hire Worker", "$200 - auto-produces", s.hire, "#0f766e")])
        s.btn("Return", lambda: s.go(s.base))

    def hire(s):
        if s.g["money"] >= 200:
            s.g["money"] -= 200
            s.g["workers"] += 1
            s.msg("You hired a worker.")
        else:
            s.msg("Not enough money.")
        s.go()

    def street(s):
        g = s.g
        have = [d for d in DRUGS if s.unlocked(d) and g["drugs"][d] > 0]
        s.title("STREET DEAL")
        if not have:
            s.info("You have no drugs.")
            return s.btn("Back", lambda: s.go(s.city))
        d = random.choice(have)
        n = min(random.randint(1, min(g["lvl"], 10)), g["drugs"][d])
        p = s.price(d, n)
        s.deal = dict(d=d, n=n, p=p)
        s.info(f"A customer wants {n} {d} at ${p} each (${p * n}).\nChoose a territory:")
        for a, r in TERR.items():
            s.btn(f"{a}  (risk {r})", lambda a=a: s.street_go(a))
        s.btn("Back", lambda: s.go(s.city))

    def street_go(s, area):
        g, D = s.g, s.deal
        r, risk = random.randint(1, 100), TERR[area]
        if r < 60:
            if g["up"]["Safe House"]:
                risk *= 0.8
            if g["up"]["Police Bribe"]:
                risk *= 0.7
            s.sell(D["d"], D["n"], D["p"], 25, 3)
            s.addrisk(risk)
        elif r < 85:
            s.msg("No customers found.")
            s.addrisk(5)
        else:
            s.msg("Police spotted you!")
            if random.random() < 0.5:
                for _ in range(2):
                    have = [d for d in DRUGS if g["drugs"][d] > 0]
                    if have:
                        g["drugs"][random.choice(have)] -= 1
                s.msg("You dropped drugs escaping!")
            else:
                fine = min(g["money"], 50)
                g["money"] -= fine
                s.msg(f"You paid a ${fine} fine.")
            s.addrisk(15)
        s.deal = None
        s.arrest()
        s.go(s.city)

    def supplier(s):
        g = s.g
        s.title("SUPPLIER")
        if g["sup"]:
            s.info("You already visited today. Come back tomorrow.")
            return s.btn("Back", lambda: s.go(s.city))
        for d, c in DRUGS.items():
            if s.avail(d):
                p = random.randint(*c["sp"])
                s.btn(f"{c['seed']}  (${p} each)", lambda d=d, p=p: s.supply(d, p))
        s.btn("Leave", lambda: s.go(s.city))

    def supply(s, d, p):
        g = s.g
        if random.random() < 0.2:
            p = int(p * 0.7)
            s.msg("Supplier gives you a discount!")
        n = s.ask(f"How many {DRUGS[d]['seed']}? (${p} each)")
        if not n:
            return
        if g["money"] < n * p:
            return s.msg("Not enough money.")
        g["sup"] = True
        if random.random() < 0.1:
            lost = int(n * p * 0.5)
            g["money"] -= lost
            s.msg(f"You got scammed! Lost ${lost}")
        else:
            g["money"] -= n * p
            g["seeds"][d] += n
            r = random.randint(2, 6)
            s.addrisk(r)
            s.msg(f"Bought {n} {DRUGS[d]['seed']}. Risk +{r}%")
            s.arrest()
        s.go(s.city)

    def market(s):
        g = s.g
        s.title("BLACK MARKET")
        s.btn("Sell Drugs (needs 20 rep)", s.bm_sell)
        for name, cost, need in (("Grow Room", 500, 1), ("Lab", 800, 3)):
            if g["st"][name]:
                s.btn(f"{name}: OWNED", None)
            elif g["lvl"] < need:
                s.btn(f"{name}: LOCKED (Level {need})", None)
            else:
                s.btn(f"Buy {name} (${cost})", lambda n=name, c=cost: s.buy(g["st"], n, c))
        if g["rec"]["Cocaine"]:
            s.btn("Cocaine Recipe: OWNED", None)
        elif g["lvl"] < 5:
            s.btn("Cocaine Recipe: LOCKED (Level 5)", None)
        else:
            s.btn("Buy Cocaine Recipe ($300)", lambda: s.buy(g["rec"], "Cocaine", 300))
        s.btn("Leave", lambda: s.go(s.city))

    def buy(s, store, key, cost):
        if s.g["money"] >= cost:
            s.g["money"] -= cost
            store[key] = True
            s.msg(f"You bought {key}!")
        else:
            s.msg("Not enough money.")
        s.go()

    def bm_sell(s):
        g = s.g
        have = [d for d in DRUGS if s.unlocked(d) and g["drugs"][d] > 0]
        if g["rep"] < 20:
            s.msg("You are not known enough.")
        elif not have:
            s.msg("You have no drugs.")
        else:
            d = random.choice(have)
            n = min(random.randint(1, min(g["lvl"], 10)), g["drugs"][d])
            s.sell(d, n, s.price(d, n, 1.5), 40, 0)
            s.addrisk(30)
            s.arrest()
        s.go()

    def upgrades(s):
        g = s.g
        s.title("UPGRADE SHOP")
        items = [("Safe House", 200), ("Police Bribe", 150), ("Chemist", 300)]
        for name, c in items:
            if not g["up"][name]:
                s.btn(f"{name} (${c})", lambda n=name, c=c: s.up(n, c))
        if g["maxp"] < 20:
            s.btn("Production +5 ($250)", lambda: s.up(None, 250))
        s.btn("Back", lambda: s.go(s.city))

    def up(s, name, cost):
        g = s.g
        if g["money"] < cost:
            s.msg("Not enough money.")
        else:
            g["money"] -= cost
            if name:
                g["up"][name] = True
                s.msg(f"{name} purchased!")
            else:
                g["maxp"] += 5
                s.msg("Production capacity +5!")
        s.go()


if __name__ == "__main__":
    App().root.mainloop()# DRUGS ARE NOT COOL - Graphical Edition (tkinter, no installs needed)
# By: Don'tDoDrugs.com | Developers: Wahbi Bakbak, Younes Alaska
import tkinter as tk
from tkinter import simpledialog
import random, json, os
try:  # sharp text on high-DPI Windows screens
    import ctypes
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    pass
SC = 1.0
GHOST = ("Back", "Leave", "Return", "Shutdown", "Exit")
PATH = {"base": "BASE", "city": "BASE  >  CITY", "street": "BASE  >  CITY  >  STREET", "supplier": "BASE  >  CITY  >  SUPPLIER",
        "market": "BASE  >  CITY  >  BLACK MARKET", "upgrades": "BASE  >  CITY  >  UPGRADES", "computer": "BASE  >  COMPUTER",
        "emails": "BASE  >  COMPUTER  >  EMAILS", "store": "BASE  >  COMPUTER  >  DRUGZON", "station": "BASE  >  DRUG STATION",
        "objectives": "BASE  >  OBJECTIVES", "jail": "PRISON"}

BG, PANEL, GOLD, TXT = "#111827", "#1f2937", "#fbbf24", "#e5e7eb"
DCOL = {"Weed": "#4ade80", "Meth": "#60a5fa", "Cocaine": "#f1f5f9"}
DRUGS = {
    "Weed":    dict(lvl=1, seed="Weed Seeds",       sp=(5, 12),  sell=(30, 50),   st="Grow Room", rec=False, bonus=1.0),
    "Meth":    dict(lvl=3, seed="Meth Ingredients", sp=(15, 25), sell=(60, 90),   st="Lab",       rec=False, bonus=1.15),
    "Cocaine": dict(lvl=5, seed="Coca Seeds",       sp=(30, 50), sell=(100, 150), st="Grow Room", rec=True,  bonus=1.3),
}
TERR = {"Downtown": 25, "Suburbs": 10, "Industrial": 18}
CUSTOMERS = ["Tom", "Jeff", "Jose", "El Chapo", "Mike", "Ali", "Viktor", "Sam", "Carlos", "Jamal"]
DIFF = {"Easy": (150, 1.08, 0.85), "Normal": (100, 1.0, 1.0), "Hard": (80, 0.95, 1.2)}  # money, price, risk
OBJ = [  # key, title, test, reward $, reward xp
    ("cash", "Earn $250 in sales", lambda g: g["total"] >= 250, 100, 50),
    ("rep", "Reach 10 reputation", lambda g: g["rep"] >= 10, 150, 60),
    ("meth", "Unlock Meth (Level 3)", lambda g: g["lvl"] >= 3, 200, 75),
    ("weed", "Hold 20 Weed", lambda g: g["drugs"]["Weed"] >= 20, 250, 100),
]


def mix(a, b, t):
    A = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    B = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(int(x + (y - x) * t) for x, y in zip(A, B))


def rrect(c, x1, y1, x2, y2, r, **kw):
    p = [x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r, x2, y2, x2 - r, y2, x1 + r, y2, x1, y2, x1, y2 - r, x1, y1 + r, x1, y1]
    return c.create_polygon(p, smooth=True, **kw)


class Btn(tk.Canvas):
    """Rounded button: drop shadow, hover lift + glow, press effect, icon, subtitle, disabled state."""
    def __init__(s, parent, text, cmd, col="#374151", w=360, h=48, sub="", icon="", key=""):
        k = SC
        w, h = int(w * k), int(h * k)
        super().__init__(parent, width=w, height=h + int(6 * k), bg=parent["bg"], highlightthickness=0)
        s.cmd, s.col, s.p, s.tp, s.w, s.h, s._run = cmd, col, 0.0, 0.0, w, h, False
        on = cmd is not None
        rrect(s, 2 * k, 5 * k, w - 2 * k, h + 3 * k, 10 * k, fill="#0b1220", outline="")
        s.body = rrect(s, 2 * k, 2 * k, w - 2 * k, h, 10 * k, fill=col if on else "#1f2937", outline="#4b5563", tags="mv")
        fg, x0 = ("white" if on else "#6b7280"), 18 * k
        if icon:
            s.create_text(32 * k, h / 2 + k, text=icon, font=("Segoe UI Emoji", 16), fill=fg, tags="mv")
            x0 = 60 * k
        s.create_text(x0, h / 2 - (8 * k if sub else 0) + k, text=text, anchor="w", font=("Segoe UI", 11, "bold"), fill=fg, tags="mv")
        if sub:
            s.create_text(x0, h / 2 + 10 * k, text=sub, anchor="w", font=("Segoe UI", 9), fill="#cbd5e1" if on else "#4b5563", tags="mv")
        if key:
            s.create_text(w - 16 * k, 15 * k, text=key, font=("Segoe UI", 8, "bold"), fill="#9ca3af", tags="mv")
        if on:
            s.config(cursor="hand2")
            s.bind("<Enter>", lambda e: s.to(1))
            s.bind("<Leave>", lambda e: s.to(0))
            s.bind("<ButtonPress-1>", lambda e: s.move("mv", 0, 2 * k))
            s.bind("<ButtonRelease-1>", s.release)

    def to(s, t):
        s.tp = t
        if not s._run:
            s._run = True
            s._step()

    def _step(s):
        try:
            n = s.p + (s.tp - s.p) * 0.5
            if abs(s.tp - n) < 0.03:
                n = s.tp
            s.move("mv", 0, -2 * SC * (n - s.p))
            s.p = n
            s.itemconfig(s.body, fill=mix(s.col, "#ffffff", 0.16 * n), outline=mix("#4b5563", GOLD, n))
            if n != s.tp:
                s.after(16, s._step)
            else:
                s._run = False
        except tk.TclError:
            pass

    def release(s, e):
        s.move("mv", 0, -2 * SC)
        if 0 <= e.x <= s.w and 0 <= e.y <= s.h:
            s.cmd()


class App:
    def __init__(s):
        global SC
        s.root = tk.Tk()
        SC = max(1.0, s.root.winfo_fpixels("1i") / 96)
        s.root.tk.call("tk", "scaling", s.root.winfo_fpixels("1i") / 72)
        s.bv = {}
        s.root.title("Drugs Are Not Cool")
        s.root.geometry(f"{int(1120*SC)}x{int(740*SC)}")
        s.root.configure(bg=BG)
        s.g, s.deal, s.cur = None, None, s.menu
        s.banner = tk.Canvas(s.root, height=int(90*SC), bg="#0b1220", highlightthickness=0)
        s.banner.pack(fill="x")
        s.draw_banner()
        tk.Label(s.root, text="1-9: Select    Esc: Base    Ctrl+S: Save    F1: Help    |    Don'tDoDrugs.com", bg="#0b1220", fg="#6b7280",
                 font=("Segoe UI", 9), anchor="w", padx=8).pack(side="bottom", fill="x")
        body = tk.Frame(s.root, bg=BG)
        body.pack(fill="both", expand=True)
        s.left = tk.Frame(body, bg=PANEL, width=int(236*SC))
        s.left.pack(side="left", fill="y", padx=6, pady=6)
        s.left.pack_propagate(False)
        s.center = tk.Frame(body, bg=BG)
        s.center.pack(side="left", fill="both", expand=True)
        lf = tk.Frame(body, bg=PANEL)
        lf.pack(side="right", fill="y", padx=6, pady=6)
        tk.Label(lf, text="EVENT LOG", font=("Segoe UI", 9, "bold"), fg=GOLD, bg=PANEL).pack(anchor="w", padx=10, pady=(8, 2))
        s.log = tk.Text(lf, width=32, bg=PANEL, fg=TXT, state="disabled", wrap="word", relief="flat", font=("Consolas", 10), padx=8)
        s.log.pack(fill="y", expand=True)
        s.log.tag_configure("good", foreground="#4ade80")
        s.log.tag_configure("bad", foreground="#f87171")
        s.menubar()
        s.go(s.menu)

    # ---------- helpers ----------
    def draw_banner(s):
        c = s.banner
        c.create_oval(900, 12, 935, 47, fill="#fde68a", outline="")
        x = 0
        while x < 1800:
            w, h = random.randint(30, 70), random.randint(25, 75)
            c.create_rectangle(x, 90 - h, x + w, 90, fill="#1e293b", outline="")
            for wx in range(x + 6, x + w - 6, 12):
                for wy in range(90 - h + 6, 84, 14):
                    if random.random() < 0.4:
                        c.create_rectangle(wx, wy, wx + 5, wy + 7, fill="#fbbf24", outline="")
            x += w + 4
        s.stars = [c.create_oval(x, y, x + 2, y + 2, fill="#64748b", outline="")
                   for x, y in ((random.randint(0, 1800), random.randint(2, 50)) for _ in range(45))]
        s.cloud = c.create_oval(100, 10, 190, 30, fill="#243247", outline="")
        c.create_text(22, 24, anchor="w", text="DRUGS ARE NOT COOL", fill="#78350f", font=("Impact", 24))
        c.create_text(20, 22, anchor="w", text="DRUGS ARE NOT COOL", fill=GOLD, font=("Impact", 24))
        c.create_text(22, 52, anchor="w", text="a Don'tDoDrugs.com satire", fill="#94a3b8", font=("Segoe UI", 9, "italic"))
        c.scale("all", 0, 0, SC, SC)
        s.tick()

    def tick(s):
        c = s.banner
        for i in s.stars:
            if random.random() < 0.15:
                c.itemconfig(i, fill=random.choice(["#fde68a", "#64748b", "#e2e8f0"]))
        c.move(s.cloud, 1, 0)
        if c.coords(s.cloud)[0] > 1800 * SC:
            c.move(s.cloud, -1900 * SC, 0)
        s.root.after(250, s.tick)

    def toast(s, t):
        l = tk.Label(s.root, text=t, bg=GOLD, fg="#111827", font=("Segoe UI", 13, "bold"), padx=18, pady=8)
        def slide(i=0):
            if not l.winfo_exists():
                return
            l.place(relx=0.5, y=int((-30 + 14 * min(i + 1, 10)) * SC), anchor="n")
            if i < 10:
                s.root.after(18, lambda: slide(i + 1))
        slide()
        s.root.after(2200, lambda: l.winfo_exists() and l.destroy())

    def hotkey(s, e):
        if e.char and e.char in "123456789" and int(e.char) <= len(s.hot):
            s.hot[int(e.char) - 1]()

    def sync_menus(s):
        st = "normal" if s.g else "disabled"
        try:
            for i in (2, 4):
                s.fm.entryconfig(i, state=st)
            for i in (0, 1, 2, 3, 4, 6):
                s.gm.entryconfig(i, state=st)
        except tk.TclError:
            pass

    def nav(s, fn):
        s.go(fn) if s.g else s.msg("Start a game first.")

    def quick_save(s):
        if s.g:
            s.save()
            s.toast("Game saved")

    def menubar(s):
        mb = tk.Menu(s.root)
        f = tk.Menu(mb, tearoff=0)
        f.add_command(label="New Game", command=lambda: s.go(s.diff_menu))
        f.add_command(label="Load Game", command=lambda: s.go(s.load_menu))
        f.add_command(label="Save", accelerator="Ctrl+S", command=s.quick_save)
        f.add_separator()
        f.add_command(label="Main Menu", command=lambda: (s.g and s.save(True), s.go(s.menu)))
        f.add_command(label="Exit", command=s.root.destroy)
        mb.add_cascade(label="File", menu=f)
        g = tk.Menu(mb, tearoff=0)
        for lbl, fn in (("Base", s.base), ("Computer", s.computer), ("City", s.city),
                        ("Drug Station", s.station), ("Objectives", s.objectives)):
            g.add_command(label=lbl, command=lambda fn=fn: s.nav(fn))
        g.add_separator()
        g.add_command(label="Sleep", command=lambda: s.g and s.sleep())
        mb.add_cascade(label="Game", menu=g)
        h = tk.Menu(mb, tearoff=0)
        h.add_command(label="How to Play", accelerator="F1", command=lambda: s.go(s.how))
        h.add_command(label="Credits", command=lambda: s.go(s.credits))
        mb.add_cascade(label="Help", menu=h)
        s.root.config(menu=mb)
        s.root.bind("<Control-s>", lambda e: s.quick_save())
        s.root.bind("<Escape>", lambda e: s.go(s.base if s.g else s.menu))
        s.root.bind("<F1>", lambda e: s.go(s.how))
        s.root.bind("<Key>", s.hotkey)
        s.root.report_callback_exception = lambda t, v, tb: s.msg(f"Error: {v}")
        s.fm, s.gm = f, g

    def section(s, t):
        f = tk.Frame(s.center, bg=BG)
        f.pack(pady=(12, 2))
        tk.Frame(f, bg="#374151", height=1, width=int(70 * SC)).pack(side="left")
        tk.Label(f, text=t, font=("Segoe UI", 8, "bold"), fg="#9ca3af", bg=BG).pack(side="left", padx=8)
        tk.Frame(f, bg="#374151", height=1, width=int(70 * SC)).pack(side="left")

    def tiles(s, items, cols=2):
        f = tk.Frame(s.center, bg=BG)
        f.pack(pady=2)
        for i, (ic, t, sub, cmd, col) in enumerate(items):
            Btn(f, t, cmd, col, 196, 62, sub, ic, s.reg(cmd)).grid(row=i // cols, column=i % cols, padx=4, pady=2)

    def float(s, t, col="#4ade80"):
        l = tk.Label(s.root, text=t, font=("Segoe UI", 22, "bold"), fg=col, bg=BG)
        l.place(relx=0.5, rely=0.55, anchor="center")
        def st(i=0):
            if not l.winfo_exists():
                return
            if i >= 24:
                return l.destroy()
            l.config(fg=mix(col, BG, i / 24))
            l.place_configure(rely=0.55 - i * 0.006)
            s.root.after(30, lambda: st(i + 1))
        st()

    def flash(s, col):
        s.banner.config(bg=col)
        s.root.after(260, lambda: s.banner.config(bg="#0b1220"))

    def bar(s, key, label, val, mx, col, right=""):
        f = tk.Frame(s.left, bg=PANEL)
        f.pack(fill="x", padx=12, pady=(10, 0))
        tk.Label(f, text=label, font=("Segoe UI", 8, "bold"), fg="#9ca3af", bg=PANEL).pack(side="left")
        tk.Label(f, text=right, font=("Segoe UI", 8), fg=TXT, bg=PANEL).pack(side="right")
        w, h = int(190 * SC), int(10 * SC)
        c = tk.Canvas(s.left, width=w, height=h, bg=PANEL, highlightthickness=0)
        c.pack(padx=12, anchor="w")
        rrect(c, 0, 0, w, h, h / 2, fill="#374151", outline="")
        a, b = s.bv.get(key, 0), min(val, mx) / mx
        s.bv[key] = b
        def st(i=1):
            if not c.winfo_exists():
                return
            x = a + (b - a) * min(1, i / 10)
            c.delete("fill")
            if x > 0:
                rrect(c, 0, 0, max(h, w * x), h, h / 2, fill=col, outline="", tags="fill")
            if i < 10:
                s.root.after(20, lambda: st(i + 1))
        st()

    def msg(s, t):
        s.log.config(state="normal")
        good = any(k in t for k in ("Sold", "LEVEL", "DONE", "UNLOCK", "ought", "produced", "agrees", "saved"))
        bad = any(k in t for k in ("RAID", "scam", "Police", "fine", "refuses", "storms", "Not enough", "dropped"))
        s.log.insert("end", "> " + t + "\n", "good" if good else "bad" if bad else "")
        s.log.see("end")
        s.log.config(state="disabled")

    def title(s, t):
        tk.Label(s.center, text=PATH.get(s.cur.__name__, ""), font=("Segoe UI", 8, "bold"), fg="#6b7280", bg=BG).pack(pady=(10, 0))
        tk.Label(s.center, text=t, font=("Segoe UI", 18, "bold"), fg=GOLD, bg=BG).pack(pady=(2, 2))
        ln = tk.Canvas(s.center, width=int(260 * SC), height=int(4 * SC), bg=BG, highlightthickness=0)
        ln.create_rectangle(0, SC, int(260 * SC), 3 * SC, fill="#b45309", outline="")
        ln.pack(pady=(0, 8))

    def info(s, t):
        tk.Label(s.center, text=t, fg=TXT, bg=BG, font=("Segoe UI", 11), wraplength=460, justify="center").pack(pady=2)

    def reg(s, cmd):
        if cmd is None:
            return ""
        s.hot.append(cmd)
        return str(len(s.hot)) if len(s.hot) <= 9 else ""

    def btn(s, t, cmd, col="#374151", sub="", icon=""):
        w, h = 360, 48
        if t in GHOST and col == "#374151":
            col, w, h = "#1f2937", 200, 40
        Btn(s.center, t, cmd, col, w, h, sub, icon, s.reg(cmd)).pack(pady=2)

    def go(s, fn=None):
        s.cur = fn or s.cur
        if s.cur != s.emails:  # drop any half-finished deal so screens never reuse stale data
            s.deal = None
        s.hot = []
        for w in s.center.winfo_children():
            w.destroy()
        if s.g:
            s.check_obj()
            if s.g["jail"] and s.cur not in (s.jail, s.objectives):
                s.cur = s.jail
        s.cur()
        s.stats()
        s.sync_menus()

    def bar(s, parent, val, mx, col):
        c = tk.Canvas(parent, width=180, height=12, bg="#374151", highlightthickness=0)
        c.create_rectangle(0, 0, 180 * min(val, mx) / mx, 12, fill=col, outline="")
        c.pack(pady=(0, 6))

    def stats(s):
        for w in s.left.winfo_children():
            w.destroy()
        g = s.g
        if not g:
            return
        def L(t, f=("Segoe UI", 10), c=TXT):
            tk.Label(s.left, text=t, font=f, fg=c, bg=PANEL, anchor="w").pack(fill="x", padx=12)
        L(g["org"], ("Segoe UI", 14, "bold"), GOLD)
        L(f"Day {g['day']}   |   {g['diff']}", c="#9ca3af")
        L(f"${g['money']:,}", ("Segoe UI", 24, "bold"), "#34d399")
        L("CASH", ("Segoe UI", 8, "bold"), "#6b7280")
        s.bar("xp", f"LEVEL {g['lvl']}", g["xp"], g["xpn"], "#60a5fa", f"{g['xp']}/{g['xpn']} XP")
        r = g["risk"]
        s.bar("risk", "HEAT", r, 100, "#34d399" if r < 50 else "#f59e0b" if r < 80 else "#ef4444",
              "SAFE" if r < 50 else "WARM" if r < 80 else "DANGER")
        row = tk.Frame(s.left, bg=PANEL)
        row.pack(fill="x", padx=12, pady=(14, 0))
        for i, (k, v) in enumerate((("REP", g["rep"]), ("CREW", g["workers"]), ("SOLUTION", g["sol"]))):
            c = tk.Frame(row, bg=PANEL)
            c.grid(row=0, column=i, padx=(0, 14))
            tk.Label(c, text=str(v), font=("Segoe UI", 15, "bold"), fg=TXT, bg=PANEL).pack()
            tk.Label(c, text=k, font=("Segoe UI", 7, "bold"), fg="#6b7280", bg=PANEL).pack()
        t = tk.Frame(s.left, bg=PANEL)
        t.pack(fill="x", padx=12, pady=(16, 0))
        for j, h in enumerate(("DRUG", "STOCK", "SEEDS")):
            tk.Label(t, text=h, font=("Segoe UI", 8, "bold"), fg="#6b7280", bg=PANEL).grid(row=0, column=j, sticky="w", padx=(0, 12))
        for i, d in enumerate(DRUGS, 1):
            ok = s.unlocked(d)
            vals = (d, g["drugs"][d], g["seeds"][d]) if ok else (d, f"Lv {DRUGS[d]['lvl']}", "locked")
            for j, v in enumerate(vals):
                col = "#6b7280" if not ok else DCOL[d] if j == 0 else TXT
                tk.Label(t, text=str(v), font=("Segoe UI", 10, "bold" if j == 0 else "normal"), fg=col, bg=PANEL).grid(row=i, column=j, sticky="w", padx=(0, 12), pady=1)
        if g["jail"]:
            L(f"\nIN JAIL - {g['jail']} days", ("Segoe UI", 11, "bold"), "#ef4444")

    # ---------- game rules ----------
    def addrisk(s, n):
        s.g["risk"] += int(n * DIFF[s.g["diff"]][2])

    def add_xp(s, n):
        g = s.g
        g["xp"] += n
        s.msg(f"+{n} XP")
        while g["xp"] >= g["xpn"]:
            g["xp"] -= g["xpn"]
            g["lvl"] += 1
            g["xpn"] += 50
            g["rep"] += 5
            s.msg(f"LEVEL UP! You are Level {g['lvl']} (+5 rep)")
            s.toast(f"LEVEL UP!  Level {g['lvl']}")
            s.flash("#78350f")
            for d, c in DRUGS.items():
                if c["lvl"] == g["lvl"]:
                    s.msg(f"NEW DRUG UNLOCKED: {d}!")

    def check_obj(s):
        g = s.g
        for key, title, test, money, xp in OBJ:
            if key not in g["obj"] and test(g):
                g["obj"].append(key)
                g["money"] += money
                s.msg(f"OBJECTIVE DONE: {title} (+${money})")
                s.toast("Objective complete!")
                s.add_xp(xp)

    def price(s, d, n, mult=1.0):
        g = s.g
        base = random.randint(*DRUGS[d]["sell"])
        return int(base * (1 + 0.1 * (n - 1)) * mult * (1 + g["rep"] * 0.02) * DRUGS[d]["bonus"] * DIFF[g["diff"]][1])

    def unlocked(s, d):
        return s.g["lvl"] >= DRUGS[d]["lvl"]

    def avail(s, d):
        c, g = DRUGS[d], s.g
        return s.unlocked(d) and g["st"][c["st"]] and (not c["rec"] or g["rec"][d])

    def sell(s, d, n, price, xp, rep):
        g = s.g
        n = min(n, g["drugs"][d])
        if n <= 0:
            s.msg(f"You don't have any {d}!")
            return 0
        g["drugs"][d] -= n
        g["money"] += price * n
        g["total"] += price * n
        g["rep"] += rep * n
        s.msg(f"Sold {n} {d} for ${price * n}")
        s.float(f"+${price * n}")
        s.add_xp(xp * n)
        return n

    def arrest(s):
        g = s.g
        if g["risk"] >= 100 and not g["jail"]:
            g["jail"] = random.randint(2, 5)
            lost = int(g["money"] * 0.3)
            g["money"] -= lost
            for _ in range(3):
                have = [d for d in DRUGS if g["drugs"][d] > 0]
                if have:
                    g["drugs"][random.choice(have)] -= 1
            g["risk"] = 0
            s.msg(f"POLICE RAID! Arrested for {g['jail']} days. Lost ${lost}.")
            s.flash("#7f1d1d")
            s.toast("BUSTED!")

    def ask(s, text):
        return simpledialog.askinteger("Amount", text, minvalue=1, parent=s.root)

    def save(s, quiet=False):
        os.makedirs("saves", exist_ok=True)
        name = "".join(c for c in s.g["org"] if c.isalnum() or c in "-_") or "save"
        with open(f"saves/save_{name}.json", "w") as f:
            json.dump(s.g, f)
        if not quiet:
            s.msg("Game saved.")

    # ---------- menus ----------
    def menu(s):
        s.g = None
        tk.Label(s.center, text="DRUGS ARE NOT COOL", font=("Impact", 36), fg=GOLD, bg=BG).pack(pady=(28, 0))
        s.info("A satire sim: crime doesn't pay.")
        tk.Label(s.center, text="Graphical Edition", font=("Segoe UI", 9, "italic"), fg="#6b7280", bg=BG).pack(pady=(0, 18))
        s.btn("Start Game", s.new_game_menu, "#047857")
        s.btn("Load Game", lambda: s.go(s.load_menu))
        s.btn("How to Play", lambda: s.go(s.how))
        s.btn("Credits", lambda: s.go(s.credits))
        s.btn("Exit", s.root.destroy, "#991b1b")

    def new_game_menu(s):
        s.go(s.diff_menu)

    def diff_menu(s):
        s.title("SELECT DIFFICULTY")
        for k, (m, p, r) in DIFF.items():
            s.btn(f"{k}  (start ${m})", lambda k=k: s.start(k))
        s.btn("Back", lambda: s.go(s.menu))

    def start(s, diff):
        org = simpledialog.askstring("Organization", "Enter your organization name:", parent=s.root)
        if not org:
            return
        s.g = dict(org=org, diff=diff, day=1, money=DIFF[diff][0], drugs={k: 0 for k in DRUGS}, seeds={k: 0 for k in DRUGS},
                   sol=0, risk=0, rep=0, lvl=1, xp=0, xpn=100, workers=0, maxp=5, jail=0, total=0,
                   st={"Grow Room": True, "Lab": False}, rec={k: False for k in DRUGS},
                   up={"Safe House": False, "Police Bribe": False, "Chemist": False},
                   obj=[], sup=False, jf=[], cust=random.sample(CUSTOMERS, random.randint(3, 5)))
        s.msg("Uncle Bob gives you his old garage as a base.")
        s.msg("Meth unlocks at Level 3, Cocaine at Level 5.")
        s.save(True)
        s.go(s.base)

    def load_menu(s):
        s.title("LOAD GAME")
        files = sorted(f for f in os.listdir("saves") if f.endswith(".json")) if os.path.isdir("saves") else []
        if not files:
            s.info("No save files found.")
        for f in files:
            s.btn(f[5:-5], lambda f=f: s.load(f))
        s.btn("Back", lambda: s.go(s.menu))

    def load(s, f):
        with open("saves/" + f) as fh:
            s.g = json.load(fh)
        s.msg("Save loaded: " + s.g["org"])
        s.go(s.base)

    def how(s):
        s.title("HOW TO PLAY")
        s.info("Buy seeds + growing solution on the computer or from the supplier, make drugs at the Drug Station, "
               "then sell by email or on the street. Sales raise risk; at 100% you get raided. Sleep lowers risk. "
               "Level up to unlock Meth (needs Lab) and Cocaine (needs recipe). Hire workers and buy upgrades.")
        s.btn("Back", lambda: s.go(s.base if s.g else s.menu))

    def credits(s):
        s.title("CREDITS")
        s.info("All rights reserved to Don'tDoDrugs.com (DDD.com)\nDevelopers: Wahbi Bakbak and Younes Alaska")
        s.btn("Back", lambda: s.go(s.base if s.g else s.menu))

    # ---------- base ----------
    def base(s):
        g = s.g
        s.title("Uncle Bob's Garage")
        s.section("OPERATIONS")
        s.tiles([("\U0001F4BB", "Computer", f"{len(g['cust'])} customers waiting", lambda: s.go(s.computer), "#1d4ed8"),
                 ("\U0001F33F", "Drug Station", "Produce stock", lambda: s.go(s.station), "#047857"),
                 ("\U0001F306", "The City", "Deal, buy, upgrade", lambda: s.go(s.city), "#6d28d9"),
                 ("\U0001F634", "Sleep", f"End day {g['day']}", s.sleep, "#475569")])
        s.section("MANAGE")
        s.tiles([("\U0001F3AF", "Objectives", f"{len(g['obj'])}/{len(OBJ)} complete", lambda: s.go(s.objectives), "#b45309"),
                 ("\U0001F4BE", "Save Game", "Ctrl+S", s.quick_save, "#0f766e")])
        s.section("SESSION")
        s.btn("Quit to Main Menu", lambda: (s.save(True), s.go(s.menu)), "#7f1d1d")

    def objectives(s):
        s.title("OBJECTIVES")
        for key, title, test, money, xp in OBJ:
            s.info(("[DONE] " if key in s.g["obj"] else "[    ] ") + f"{title}  (+${money}, +{xp} XP)")
        s.btn("Back", lambda: s.go(s.base))

    def sleep(s):
        g = s.g
        g["day"] += 1
        g["sup"], g["jf"] = False, []
        if g["jail"]:
            g["jail"] -= 1
            s.msg("You are in jail." if g["jail"] else "You were released from jail.")
        else:
            g["risk"] = max(0, g["risk"] - 20)
            s.work()
            s.arrest()
        g["cust"] = random.sample(CUSTOMERS, random.randint(3, 5))
        s.save(True)
        s.msg(f"Day {g['day']} begins.")
        s.go(s.base)

    def work(s):
        g, out = s.g, {}
        for _ in range(g["workers"]):
            ok = [d for d in DRUGS if s.avail(d) and g["seeds"][d] > 0 and g["sol"] > 0]
            if not ok:
                break
            d = random.choice(ok)
            g["seeds"][d] -= 1
            g["sol"] -= 1
            n = 2 if g["up"]["Chemist"] else 1
            g["drugs"][d] += n
            out[d] = out.get(d, 0) + n
        if out:
            s.msg("Workers produced: " + ", ".join(f"{k} {v}" for k, v in out.items()))

    # ---------- jail ----------
    def jail(s):
        g = s.g
        s.title(f"JAIL - {g['jail']} days left")
        if "t" not in g["jf"]:
            s.btn("Train (reduce risk)", lambda: s.jail_do("t"))
        if "r" not in g["jf"]:
            s.btn("Build Reputation", lambda: s.jail_do("r"))
        if "l" not in g["jf"]:
            s.btn("Call Lawyer ($100)", lambda: s.jail_do("l"))
        s.btn("Sleep", s.sleep)

    def jail_do(s, k):
        g = s.g
        if k == "l":
            if g["money"] < 100:
                return s.msg("Not enough money.")
            g["money"] -= 100
            g["jail"] = max(0, g["jail"] - random.randint(1, 2))
            s.msg("Lawyer shortened your sentence.")
        elif k == "t":
            g["risk"] = max(0, g["risk"] - random.randint(5, 15))
            s.msg("You trained in the yard.")
        else:
            n = random.randint(1, 5)
            g["rep"] += n
            s.msg(f"+{n} reputation in prison.")
        g["jf"].append(k)
        s.go()

    # ---------- station ----------
    def station(s):
        g = s.g
        s.title("DRUG STATION")
        s.info(f"Max production per visit: {g['maxp']}")
        shown = False
        for d in DRUGS:
            if s.avail(d):
                shown = True
                s.btn(f"Make {d}", lambda d=d: s.make(d))
        if not shown:
            s.info("You don't have the required station or recipe!")
        s.btn("Back", lambda: s.go(s.base))

    def make(s, d):
        g = s.g
        n = s.ask(f"How many {d} to make? (max {g['maxp']})")
        if not n:
            return
        if n > g["maxp"]:
            return s.msg(f"You can only produce {g['maxp']} at once.")
        if g["seeds"][d] < n or g["sol"] < n:
            return s.msg("Not enough materials.")
        g["seeds"][d] -= n
        g["sol"] -= n
        out = n * (2 if g["up"]["Chemist"] else 1)
        g["drugs"][d] += out
        s.msg(f"You produced {out} {d}.")
        s.go()

    # ---------- computer ----------
    def computer(s):
        s.title("DESKTOP")
        s.section("APPS")
        s.tiles([("\U0001F4E7", "Emails", f"{len(s.g['cust'])} waiting", lambda: s.go(s.emails), "#1d4ed8"),
                 ("\U0001F6D2", "Drugzon", "Seeds & solution", lambda: s.go(s.store), "#b45309")])
        s.btn("Shutdown", lambda: s.go(s.base))

    def store(s):
        g = s.g
        s.title("DRUGZON")
        for d, c in DRUGS.items():
            if s.avail(d):
                p = random.randint(*c["sp"])
                s.btn(f"{c['seed']}  (${p} each)", lambda d=d, p=p: s.buy_seed(d, p))
        s.btn("Growing Solution ($15 each)", lambda: s.buy_sol())
        s.btn("Back", lambda: s.go(s.computer))

    def buy_seed(s, d, p):
        n = s.ask(f"How many {DRUGS[d]['seed']}?")
        if n and s.g["money"] >= n * p:
            s.g["money"] -= n * p
            s.g["seeds"][d] += n
            s.msg(f"Bought {n} {DRUGS[d]['seed']} for ${n * p}.")
        elif n:
            s.msg("Not enough money.")
        s.go()

    def buy_sol(s):
        n = s.ask("How many growing solutions?")
        if n and s.g["money"] >= n * 15:
            s.g["money"] -= n * 15
            s.g["sol"] += n
            s.msg(f"Bought {n} growing solution.")
        elif n:
            s.msg("Not enough money.")
        s.go()

    def emails(s):
        g = s.g
        if not s.deal:
            have = [d for d in DRUGS if s.unlocked(d) and g["drugs"][d] > 0]
            s.title("INBOX")
            if not g["cust"]:
                s.info("No more customers today.")
                return s.btn("Back", lambda: s.go(s.computer))
            if not have:
                s.info("You have no drugs to sell!")
                return s.btn("Back", lambda: s.go(s.computer))
            d, n = random.choice(have), random.randint(1, min(g["lvl"], 10))
            p = s.price(d, n)
            s.deal = dict(who=g["cust"].pop(), d=d, n=n, p=p, cap=int(p * 1.6), pat=3)
        D = s.deal
        s.title("NEW EMAIL")
        s.info(f"From: {D['who']}\nSubject: Need {D['d']}\nI need {D['n']} {D['d']}. Will pay ${D['p']} each.")
        s.info("Patience: " + "*" * D["pat"])
        s.btn("Send", lambda: s.email_send())
        s.btn("Haggle (+12%)", lambda: s.haggle())
        s.btn("Next Email", lambda: (setattr(s, "deal", None), s.go()))
        s.btn("Back", lambda: (setattr(s, "deal", None), s.go(s.computer)))

    def email_send(s):
        D = s.deal
        s.deal = None
        if s.g["drugs"][D["d"]] < D["n"]:
            s.msg(f"Not enough {D['d']}! Need {D['n']}.")
        else:
            s.sell(D["d"], D["n"], D["p"], 20, 2)
        s.go()

    def haggle(s):
        D, g = s.deal, s.g
        chance = 0.6 + min(g["rep"], 50) * 0.004 if D["p"] < D["cap"] else 0.05
        if random.random() < chance:
            D["p"] = min(int(D["p"] * 1.12) + 1, D["cap"])
            s.msg(f"{D['who']} agrees to ${D['p']} each.")
        else:
            D["pat"] -= 1
            s.msg(f"{D['who']} refuses to pay more.")
            if D["pat"] <= 0:
                s.msg(f"{D['who']} storms off. Deal's off!")
                s.deal = None
        s.go()

    # ---------- city ----------
    def city(s):
        s.title("THE CITY")
        s.section("TRADE")
        s.tiles([("\U0001F4B5", "Street Deal", "Sell for cash", lambda: s.go(s.street), "#047857"),
                 ("\U0001F4E6", "Supplier", "Buy seeds (1x/day)", lambda: s.go(s.supplier), "#1d4ed8"),
                 ("\U0001F576", "Black Market", "Rep 20+ / stations", lambda: s.go(s.market), "#6d28d9"),
                 ("\U0001F527", "Upgrades", "Permanent perks", lambda: s.go(s.upgrades), "#b45309")])
        s.section("CREW")
        s.tiles([("\U0001F477", "Hire Worker", "$200 - auto-produces", s.hire, "#0f766e")])
        s.btn("Return", lambda: s.go(s.base))

    def hire(s):
        if s.g["money"] >= 200:
            s.g["money"] -= 200
            s.g["workers"] += 1
            s.msg("You hired a worker.")
        else:
            s.msg("Not enough money.")
        s.go()

    def street(s):
        g = s.g
        have = [d for d in DRUGS if s.unlocked(d) and g["drugs"][d] > 0]
        s.title("STREET DEAL")
        if not have:
            s.info("You have no drugs.")
            return s.btn("Back", lambda: s.go(s.city))
        d = random.choice(have)
        n = min(random.randint(1, min(g["lvl"], 10)), g["drugs"][d])
        p = s.price(d, n)
        s.deal = dict(d=d, n=n, p=p)
        s.info(f"A customer wants {n} {d} at ${p} each (${p * n}).\nChoose a territory:")
        for a, r in TERR.items():
            s.btn(f"{a}  (risk {r})", lambda a=a: s.street_go(a))
        s.btn("Back", lambda: s.go(s.city))

    def street_go(s, area):
        g, D = s.g, s.deal
        r, risk = random.randint(1, 100), TERR[area]
        if r < 60:
            if g["up"]["Safe House"]:
                risk *= 0.8
            if g["up"]["Police Bribe"]:
                risk *= 0.7
            s.sell(D["d"], D["n"], D["p"], 25, 3)
            s.addrisk(risk)
        elif r < 85:
            s.msg("No customers found.")
            s.addrisk(5)
        else:
            s.msg("Police spotted you!")
            if random.random() < 0.5:
                for _ in range(2):
                    have = [d for d in DRUGS if g["drugs"][d] > 0]
                    if have:
                        g["drugs"][random.choice(have)] -= 1
                s.msg("You dropped drugs escaping!")
            else:
                fine = min(g["money"], 50)
                g["money"] -= fine
                s.msg(f"You paid a ${fine} fine.")
            s.addrisk(15)
        s.deal = None
        s.arrest()
        s.go(s.city)

    def supplier(s):
        g = s.g
        s.title("SUPPLIER")
        if g["sup"]:
            s.info("You already visited today. Come back tomorrow.")
            return s.btn("Back", lambda: s.go(s.city))
        for d, c in DRUGS.items():
            if s.avail(d):
                p = random.randint(*c["sp"])
                s.btn(f"{c['seed']}  (${p} each)", lambda d=d, p=p: s.supply(d, p))
        s.btn("Leave", lambda: s.go(s.city))

    def supply(s, d, p):
        g = s.g
        if random.random() < 0.2:
            p = int(p * 0.7)
            s.msg("Supplier gives you a discount!")
        n = s.ask(f"How many {DRUGS[d]['seed']}? (${p} each)")
        if not n:
            return
        if g["money"] < n * p:
            return s.msg("Not enough money.")
        g["sup"] = True
        if random.random() < 0.1:
            lost = int(n * p * 0.5)
            g["money"] -= lost
            s.msg(f"You got scammed! Lost ${lost}")
        else:
            g["money"] -= n * p
            g["seeds"][d] += n
            r = random.randint(2, 6)
            s.addrisk(r)
            s.msg(f"Bought {n} {DRUGS[d]['seed']}. Risk +{r}%")
            s.arrest()
        s.go(s.city)

    def market(s):
        g = s.g
        s.title("BLACK MARKET")
        s.btn("Sell Drugs (needs 20 rep)", s.bm_sell)
        for name, cost, need in (("Grow Room", 500, 1), ("Lab", 800, 3)):
            if g["st"][name]:
                s.btn(f"{name}: OWNED", None)
            elif g["lvl"] < need:
                s.btn(f"{name}: LOCKED (Level {need})", None)
            else:
                s.btn(f"Buy {name} (${cost})", lambda n=name, c=cost: s.buy(g["st"], n, c))
        if g["rec"]["Cocaine"]:
            s.btn("Cocaine Recipe: OWNED", None)
        elif g["lvl"] < 5:
            s.btn("Cocaine Recipe: LOCKED (Level 5)", None)
        else:
            s.btn("Buy Cocaine Recipe ($300)", lambda: s.buy(g["rec"], "Cocaine", 300))
        s.btn("Leave", lambda: s.go(s.city))

    def buy(s, store, key, cost):
        if s.g["money"] >= cost:
            s.g["money"] -= cost
            store[key] = True
            s.msg(f"You bought {key}!")
        else:
            s.msg("Not enough money.")
        s.go()

    def bm_sell(s):
        g = s.g
        have = [d for d in DRUGS if s.unlocked(d) and g["drugs"][d] > 0]
        if g["rep"] < 20:
            s.msg("You are not known enough.")
        elif not have:
            s.msg("You have no drugs.")
        else:
            d = random.choice(have)
            n = min(random.randint(1, min(g["lvl"], 10)), g["drugs"][d])
            s.sell(d, n, s.price(d, n, 1.5), 40, 0)
            s.addrisk(30)
            s.arrest()
        s.go()

    def upgrades(s):
        g = s.g
        s.title("UPGRADE SHOP")
        items = [("Safe House", 200), ("Police Bribe", 150), ("Chemist", 300)]
        for name, c in items:
            if not g["up"][name]:
                s.btn(f"{name} (${c})", lambda n=name, c=c: s.up(n, c))
        if g["maxp"] < 20:
            s.btn("Production +5 ($250)", lambda: s.up(None, 250))
        s.btn("Back", lambda: s.go(s.city))

    def up(s, name, cost):
        g = s.g
        if g["money"] < cost:
            s.msg("Not enough money.")
        else:
            g["money"] -= cost
            if name:
                g["up"][name] = True
                s.msg(f"{name} purchased!")
            else:
                g["maxp"] += 5
                s.msg("Production capacity +5!")
        s.go()


if __name__ == "__main__":
    App().root.mainloop()
