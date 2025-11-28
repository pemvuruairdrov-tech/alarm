# history_window.py
import tkinter as tk
from tkinter import ttk, messagebox
import subprocess, platform, re, webbrowser, threading, time
from history_manager import get_history, clear_history


def open_history_window(parent):
    win = tk.Toplevel(parent)
    win.title("History Alarm")
    win.geometry("780x420")
    win.resizable(True, True)

    cols = ("Done", "Alarm Time", "Info", "Link", "Triggered At")
    tree = ttk.Treeview(win, columns=cols, show="headings", height=16)
    for c, w in zip(cols, [60, 140, 240, 200, 140]):
        tree.heading(c, text=c)
        tree.column(c, width=w, anchor="w")

    from datetime import datetime

    def time_ago(ts):
        try:
            t = datetime.strptime(ts, "%Y-%m-%d %H:%M:%S")
            diff = datetime.now() - t
            s = diff.total_seconds()
            if s < 60:
                return f"{int(s)} detik lalu"
            elif s < 3600:
                return f"{int(s // 60)} menit lalu"
            elif s < 86400:
                return f"{int(s // 3600)} jam lalu"
            elif s < 172800:
                return "kemarin"
            elif s < 604800:
                return f"{int(s // 86400)} hari lalu"
            else:
                return t.strftime("%d %b %Y")
        except Exception:
            return ts

    for row in get_history():
        alarm_time, info, url, triggered_at = row
        tree.insert("", tk.END, values=("[ ]", alarm_time, info, url, time_ago(triggered_at)))

    # === Fungsi pembuka link aman tanpa ambil fokus ===
    def safe_open_link(u):
        """Buka URL lalu pastikan jendela history segera kembali fokus (mirip smart_alarm_gui)."""
        try:
            system = platform.system()
            if system == "Windows":
                subprocess.Popen(f'start "" "{u}"', shell=True,
                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            elif system == "Darwin":
                subprocess.Popen(["open", u], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            else:
                subprocess.Popen(["xdg-open", u], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except Exception:
            try:
                webbrowser.open(u, new=2, autoraise=False)
            except Exception:
                pass

        # segera bawa jendela history ke depan (tetap -topmost sebentar)
        try:
            win.lift()
            win.attributes("-topmost", True)
            win.after(1000, lambda: win.attributes("-topmost", False))
        except Exception:
            pass


    # === Klik kolom Done ===
    def on_click_done(event):
        item = tree.identify_row(event.y)
        col = tree.identify_column(event.x)
        if col != "#1" or not item:
            return

        vals = list(tree.item(item, "values"))
        if vals[0] == "[ ]":
            vals[0] = "[✔]"
            tree.item(item, values=vals)
            alarm_time, info, url = vals[1], vals[2], vals[3]
            try:
                tree.delete(item)
            except Exception:
                pass
        else:
            vals[0] = "[ ]"
            tree.item(item, values=vals)

    # === Ctrl+Click kolom Link ===
    def on_ctrl_click_link(event):
        if not (event.state & 0x0004):  # pastikan Ctrl ditekan
            return
        item = tree.identify_row(event.y)
        col = tree.identify_column(event.x)
        if col != "#4" or not item:
            return

        vals = list(tree.item(item, "values"))
        url = vals[3].strip()
        if not url or url.lower() in ["none", "nan"]:
            return
        if not re.match(r"^https?://", url, re.IGNORECASE):
            return

        threading.Thread(target=lambda: safe_open_link(url), daemon=True).start()

    # === Binding event ===
    tree.bind("<Button-1>", on_click_done)
    tree.bind("<Control-Button-1>", on_ctrl_click_link)

    tree.pack(padx=10, pady=10, fill="both", expand=True)

    frame = tk.Frame(win)
    frame.pack(pady=6)

    def do_clear():
        if messagebox.askyesno("Confirm", "Hapus semua history?"):
            clear_history()
            for r in tree.get_children():
                tree.delete(r)

    ttk.Button(frame, text="Clear History", command=do_clear).grid(row=0, column=0, padx=6)
    ttk.Button(frame, text="Close", command=win.destroy).grid(row=0, column=1, padx=6)
