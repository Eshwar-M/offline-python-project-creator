"""
Offline Python Project Creator
Windows desktop utility for creating isolated projects from local wheels.
"""

from pathlib import Path
import os
import queue
import re
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import ttk, messagebox

BASE_DIR = Path(r"D:\Python_Offline_Setup")
WHEELS_DIR = BASE_DIR / "packages" / "wheels"
TEMPLATES_DIR = BASE_DIR / "templates"
DEFAULT_PROJECTS_DIR = Path(r"D:\Projects")

PROFILES = {
    "OpenCV": "opencv.txt",
    "Machine Vision": "machine_vision.txt",
    "GUI Development": "gui.txt",
    "Data Science": "data_science.txt",
    "Development Tools": "development.txt",
    "Full Package Set": "full.txt",
}


class ProjectCreator:
    def __init__(self, root):
        self.root = root
        self.root.title("Offline Python Project Creator")
        self.root.geometry("780x700")
        self.root.minsize(620, 520)

        self.messages = queue.Queue()
        self.creating = False
        self.profile_vars = {
            name: tk.BooleanVar(value=(name == "OpenCV"))
            for name in PROFILES
        }

        self._build_ui()
        self.root.after(100, self._process_messages)

    def _build_ui(self):
        outer = ttk.Frame(self.root)
        outer.pack(fill="both", expand=True)

        canvas = tk.Canvas(outer, highlightthickness=0)
        scrollbar = ttk.Scrollbar(outer, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        content = ttk.Frame(canvas, padding=16)
        window_id = canvas.create_window((0, 0), window=content, anchor="nw")

        content.bind(
            "<Configure>",
            lambda _event: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        canvas.bind(
            "<Configure>",
            lambda event: canvas.itemconfigure(window_id, width=event.width)
        )
        canvas.bind_all(
            "<MouseWheel>",
            lambda event: canvas.yview_scroll(int(-event.delta / 120), "units")
        )

        ttk.Label(
            content, text="Offline Python Project Creator",
            font=("Segoe UI", 18, "bold")
        ).pack(anchor="w", pady=(0, 4))
        ttk.Label(
            content,
            text="Create isolated projects using packages stored on your computer."
        ).pack(anchor="w", pady=(0, 14))

        details = ttk.LabelFrame(content, text="Project details", padding=12)
        details.pack(fill="x", pady=6)

        self.project_name = tk.StringVar(value="My_Python_Project")
        self.project_location = tk.StringVar(value=str(DEFAULT_PROJECTS_DIR))

        ttk.Label(details, text="Project name").pack(anchor="w")
        ttk.Entry(details, textvariable=self.project_name).pack(fill="x", pady=(3, 10))
        ttk.Label(details, text="Parent folder").pack(anchor="w")
        ttk.Entry(details, textvariable=self.project_location).pack(fill="x", pady=3)

        profiles = ttk.LabelFrame(
            content, text="Package profiles (you can select more than one)", padding=12
        )
        profiles.pack(fill="x", pady=6)
        for name, variable in self.profile_vars.items():
            ttk.Checkbutton(profiles, text=name, variable=variable).pack(anchor="w", pady=2)

        ttk.Label(
            content,
            text=f"Local wheel repository: {WHEELS_DIR}",
            wraplength=700
        ).pack(anchor="w", pady=8)

        status_frame = ttk.LabelFrame(content, text="Status log", padding=8)
        status_frame.pack(fill="both", expand=True, pady=6)
        self.status = tk.Text(status_frame, height=13, wrap="word", state="disabled")
        self.status.pack(fill="both", expand=True)

        footer = ttk.Frame(self.root, padding=10)
        footer.pack(side="bottom", fill="x")
        self.create_button = ttk.Button(
            footer, text="CREATE PROJECT", command=self.create_project
        )
        self.create_button.pack(side="left", padx=4)
        ttk.Button(footer, text="CLEAR LOG", command=self.clear_log).pack(side="left", padx=4)
        ttk.Button(footer, text="EXIT", command=self.root.destroy).pack(side="right", padx=4)

        self._log(f"Python interpreter: {sys.executable}")
        self._log(f"Python version: {sys.version.split()[0]}")
        self._log("Ready. Confirm the wheel folder and profile files exist before creating a project.")

    def _log(self, message):
        self.messages.put(("log", message))

    def _process_messages(self):
        try:
            while True:
                kind, payload = self.messages.get_nowait()
                if kind == "log":
                    self.status.configure(state="normal")
                    self.status.insert("end", payload + "\n")
                    self.status.see("end")
                    self.status.configure(state="disabled")
                elif kind == "finished":
                    self.creating = False
                    self.create_button.configure(state="normal")
                    if payload:
                        messagebox.showinfo("Complete", "Project created successfully.")
                    else:
                        messagebox.showerror(
                            "Failed",
                            "Project creation failed. Review the status log for details."
                        )
        except queue.Empty:
            pass
        self.root.after(100, self._process_messages)

    def clear_log(self):
        if self.creating:
            return
        self.status.configure(state="normal")
        self.status.delete("1.0", "end")
        self.status.configure(state="disabled")

    def create_project(self):
        if self.creating:
            return

        name = self.project_name.get().strip()
        parent = Path(self.project_location.get().strip()).expanduser()

        if not name or not re.fullmatch(r"[A-Za-z0-9_-]+", name):
            messagebox.showerror(
                "Invalid project name",
                "Use letters, numbers, underscores, and hyphens only."
            )
            return
        if not parent.exists() or not parent.is_dir():
            messagebox.showerror(
                "Invalid parent folder",
                "Create the parent folder first, then enter its path."
            )
            return
        if not WHEELS_DIR.is_dir():
            messagebox.showerror(
                "Wheel repository not found",
                f"Expected folder:\n{WHEELS_DIR}"
            )
            return
        if not TEMPLATES_DIR.is_dir():
            messagebox.showerror(
                "Templates not found",
                f"Expected folder:\n{TEMPLATES_DIR}"
            )
            return

        selected = [name for name, var in self.profile_vars.items() if var.get()]
        if not selected:
            messagebox.showerror("No profile selected", "Select at least one package profile.")
            return

        project_path = parent / name
        if project_path.exists():
            messagebox.showerror(
                "Project already exists",
                f"The folder already exists:\n{project_path}"
            )
            return

        self.creating = True
        self.create_button.configure(state="disabled")
        self.clear_log()

        thread = threading.Thread(
            target=self._create_worker,
            args=(name, project_path, selected),
            daemon=True
        )
        thread.start()

    def _read_profile_packages(self, selected):
        packages = []
        for profile_name in selected:
            profile_file = TEMPLATES_DIR / PROFILES[profile_name]
            if not profile_file.is_file():
                raise FileNotFoundError(f"Missing profile file: {profile_file}")
            for raw_line in profile_file.read_text(encoding="utf-8").splitlines():
                package = raw_line.strip()
                if package and not package.startswith("#") and package not in packages:
                    packages.append(package)
        return packages

    def _run(self, command, description):
        self._log(description)
        result = subprocess.run(
            command, capture_output=True, text=True, errors="replace"
        )
        if result.stdout.strip():
            self._log(result.stdout.strip())
        if result.stderr.strip():
            self._log(result.stderr.strip())
        if result.returncode:
            raise RuntimeError(
                f"{description} failed with exit code {result.returncode}."
            )

    def _create_worker(self, name, project_path, selected):
        success = False
        try:
            self._log(f"Creating project: {name}")
            self._log("Selected profiles: " + ", ".join(selected))
            packages = self._read_profile_packages(selected)
            self._log("Unique packages: " + (", ".join(packages) if packages else "(none)"))

            project_path.mkdir(parents=False, exist_ok=False)
            venv_path = project_path / "venv"

            self._run(
                [sys.executable, "-m", "venv", str(venv_path)],
                "Creating virtual environment"
            )
            python_exe = venv_path / "Scripts" / "python.exe"
            if not python_exe.is_file():
                raise FileNotFoundError(f"Virtual environment Python not found: {python_exe}")

            (project_path / "requirements.txt").write_text(
                "\n".join(packages) + ("\n" if packages else ""),
                encoding="utf-8"
            )
            (project_path / "main.py").write_text(
                '"""Main entry point for this project."""\n\n'
                'def main():\n'
                '    print("Hello from your Python project!")\n\n'
                'if __name__ == "__main__":\n'
                '    main()\n',
                encoding="utf-8"
            )
            (project_path / "README.md").write_text(
                f"# {name}\n\n"
                "Created with Offline Python Project Creator.\n\n"
                "Activate the environment from this folder:\n\n"
                "```bat\nvenv\\Scripts\\activate\n```\n\n"
                "Run the starter program:\n\n"
                "```bat\npython main.py\n```\n",
                encoding="utf-8"
            )
            (project_path / ".gitignore").write_text(
                "venv/\n__pycache__/\n*.py[cod]\n.pytest_cache/\n.env\n",
                encoding="utf-8"
            )

            if packages:
                self._run(
                    [
                        str(python_exe), "-m", "pip", "install",
                        "--no-index", f"--find-links={WHEELS_DIR}",
                        "-r", str(project_path / "requirements.txt")
                    ],
                    "Installing packages from local wheels"
                )
                self._run(
                    [str(python_exe), "-m", "pip", "check"],
                    "Checking installed package dependencies"
                )

            self._log(f"SUCCESS: project created at {project_path}")
            success = True

        except Exception as exc:
            self._log(f"ERROR: {exc}")
            self._log(
                "A partial project folder may remain. Review it before deleting or retrying."
            )
        finally:
            self.messages.put(("finished", success))


if __name__ == "__main__":
    app_root = tk.Tk()
    ProjectCreator(app_root)
    app_root.mainloop()
