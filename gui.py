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
    window.geometry("980x540")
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

    def launch(script, *args, external=False):
        for button in buttons:
            button.configure(state="disabled")
        output.delete("1.0", "end")
        def worker():
            try:
                with subprocess.Popen(([script, *args] if external else [sys.executable, *(["--tool", script] if getattr(sys, "frozen", False) else [str(ROOT / script)]), *args]),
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

    def verify_backup():
        archive = filedialog.askopenfilename(title="Select backup archive", filetypes=[("ZIP archive", "*.zip")])
        if archive:
            launch("ue_toolkit.py", "verify-backup", archive)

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

    def textures():
        folder = filedialog.askdirectory(title="Select texture directory")
        if folder:
            launch("textures.py", folder)

    def convert():
        blender = filedialog.askopenfilename(title="Select Blender executable")
        if not blender:
            return
        source = filedialog.askopenfilename(filetypes=[("Meshes", "*.fbx *.obj")])
        if not source:
            return
        target = filedialog.asksaveasfilename(defaultextension=".obj", filetypes=[("OBJ", "*.obj"), ("FBX", "*.fbx")])
        if target:
            launch(blender, "--background", "--factory-startup", "--python-exit-code", "1", "--python", str(ROOT / "blender_convert.py"), "--", source, target, external=True)

    for label, action in [("Inventory", inventory), ("Backup", backup), ("Verify backup", verify_backup),
                          ("Analyze log", analyze), ("Find engines", lambda: launch("discover.py")),
                          ("Cook", cook), ("Textures", textures), ("Convert mesh", convert)]:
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
    if len(sys.argv) > 2 and sys.argv[1] == "--tool":
        import runpy
        import ue_toolkit, cook, discover, textures
        modules = {"ue_toolkit.py": "ue_toolkit", "cook.py": "cook", "discover.py": "discover", "textures.py": "textures"}
        module = modules[sys.argv[2]]
        sys.argv = sys.argv[2:]
        runpy.run_module(module, run_name="__main__")
    else:
        main()
