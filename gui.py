"""Desktop launcher for UE Automation Toolkit."""
import subprocess
import sys
import threading
import queue
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

ROOT = Path(__file__).resolve().parent

def main():
    window = tk.Tk()
    window.title("UE Automation Toolkit")
    window.geometry("760x540")
    panel = ttk.Frame(window, padding=16)
    panel.pack(fill="both", expand=True)
    ttk.Label(panel, text="UE Automation Toolkit", font=("Segoe UI", 20)).pack(anchor="w")
    ttk.Label(panel, text="Experimental project utilities").pack(anchor="w")
    output = tk.Text(panel, height=18, wrap="word")
    controls = ttk.Frame(panel)
    controls.pack(fill="x", pady=12)
    output.pack(fill="both", expand=True)
    events = queue.Queue()
    buttons = []

    def launch(script, *args):
        for button in buttons:
            button.configure(state="disabled")
        output.delete("1.0", "end")
        def worker():
            try:
                with subprocess.Popen([sys.executable, str(ROOT / script), *args],
                                      stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                      text=True, errors="replace", shell=False) as proc:
                    for line in proc.stdout:
                        events.put(("line", line))
                    events.put(("line", f"\nExit code: {proc.wait()}\n"))
            except Exception as exc:
                events.put(("line", str(exc)))
            finally:
                events.put(("done", ""))
        threading.Thread(target=worker, daemon=True).start()

    def poll():
        try:
            while True:
                kind, value = events.get_nowait()
                if kind == "line":
                    output.insert("end", value)
                    output.see("end")
                else:
                    for button in buttons:
                        button.configure(state="normal")
        except queue.Empty:
            pass
        window.after(100, poll)

    def inventory():
        project = filedialog.askdirectory(title="Select project directory")
        if project:
            launch("ue_toolkit.py", "inventory", project)

    def backup():
        project = filedialog.askdirectory(title="Select project directory")
        if not project:
            return
        target = filedialog.asksaveasfilename(defaultextension=".zip", filetypes=[("ZIP archive", "*.zip")])
        if target:
            launch("ue_toolkit.py", "backup", project, target)

    def analyze():
        log = filedialog.askopenfilename(filetypes=[("Log files", "*.log"), ("All files", "*")])
        if log:
            launch("ue_toolkit.py", "analyze", log)

    def cook():
        engine = filedialog.askdirectory(title="Select Unreal Engine installation")
        if not engine:
            return
        project = filedialog.askopenfilename(filetypes=[("Unreal project", "*.uproject")])
        if not project:
            return
        answer = messagebox.askyesnocancel("Cooking", "Start cooking now? Choose No to preview the command only.")
        if answer is not None:
            launch("cook.py", engine, project, *(["--execute"] if answer else []))

    for label, action in [("Inventory", inventory), ("Backup", backup),
                          ("Analyze log", analyze), ("Find engines", lambda: launch("discover.py")),
                          ("Cook", cook)]:
        button = ttk.Button(controls, text=label, command=action)
        button.pack(side="left", padx=3)
        buttons.append(button)
    def close():
        if any(str(b.cget("state")) == "disabled" for b in buttons):
            messagebox.showwarning("Operation running", "Wait until the current operation finishes.")
        else:
            window.destroy()
    window.protocol("WM_DELETE_WINDOW", close)
    poll()
    window.mainloop()

if __name__ == "__main__":
    main()
