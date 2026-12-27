# Offline Python Project Creator (Windows)

Create isolated Python projects and install dependencies from a local wheel folder — without an internet connection during project creation.

This repository turns a practical setup walkthrough into a reusable guide and starter application. It is intended for Windows 10/11 users who want to prepare Python packages once, then create projects later while offline.

## What it does

- Detects and uses the Python interpreter running the creator.
- Creates a separate `venv` for every project.
- Combines one or more package profiles without duplicate package names.
- Installs packages from a local wheel repository using `pip --no-index`.
- Creates `main.py`, `README.md`, `requirements.txt`, and `.gitignore`.
- Provides a Tkinter graphical interface with a scrollable page, checkboxes, and a status log.

> **Important:** The Python version, Windows architecture, and package wheels must be compatible. A wheel downloaded for one Python version or operating system may not work on another. Prepare the wheel repository for the same target environment in which you plan to use it.

## Repository contents

```text
offline-python-project-creator/
├── README.md
├── LICENSE
├── .gitignore
├── project_creator_gui.py
├── create_project.bat
├── download_packages.bat
├── templates/
│   ├── opencv.txt
│   ├── machine_vision.txt
│   ├── gui.txt
│   ├── data_science.txt
│   ├── development.txt
│   └── full.txt
└── scripts/
    └── verify_install.py
```

The wheel files are **not** committed to this repository. They can be large and may vary by Python version and platform. Keep them in a separate local folder or publish them as a separate release/artifact if appropriate.

---

## 1. Install Python

1. Install a standard 64-bit Python build from the [official Python downloads page](https://www.python.org/downloads/).
2. During setup, enable **Add Python to PATH** and ensure `pip` and the Python launcher are installed.
3. Open a new Command Prompt and check:

```bat
python --version
python -m pip --version
where python
python -m venv --help
```

Use one consistent Python installation for downloading wheels and creating projects. An existing Anaconda installation is not required.

### Confirm virtual environments work

```bat
mkdir "%USERPROFILE%\OfflinePythonTest"
python -m venv "%USERPROFILE%\OfflinePythonTest\venv"
"%USERPROFILE%\OfflinePythonTest\venv\Scripts\activate"
python --version
python -m pip --version
deactivate
```

If this test fails, fix the Python installation before continuing.

## 2. Create the local folders

Choose a location with enough disk space. The examples use `D:\Python_Offline_Setup` and `D:\Projects`; change these paths if your computer uses a different drive.

```bat
mkdir D:\Python_Offline_Setup
mkdir D:\Python_Offline_Setup\packages
mkdir D:\Python_Offline_Setup\packages\wheels
mkdir D:\Python_Offline_Setup\templates
mkdir D:\Projects
```

Copy this repository's `templates` folder into `D:\Python_Offline_Setup\templates`.

Your local setup will look like this:

```text
D:\
├── Python_Offline_Setup\
│   ├── packages\
│   │   └── wheels\
│   └── templates\
└── Projects\
```

## 3. Download packages while online

Connect to the internet only for this preparation step. Open Command Prompt and run the commands below. They download package wheels and their dependencies into the same folder.

```bat
python -m pip download --only-binary=:all: --dest D:\Python_Offline_Setup\packages\wheels opencv-python numpy pillow
python -m pip download --only-binary=:all: --dest D:\Python_Offline_Setup\packages\wheels PySide6
python -m pip download --only-binary=:all: --dest D:\Python_Offline_Setup\packages\wheels pandas matplotlib scipy scikit-learn
python -m pip download --only-binary=:all: --dest D:\Python_Offline_Setup\packages\wheels pytest requests PyYAML tqdm
```

`--only-binary=:all:` asks pip to download wheels rather than source distributions. If pip reports **No matching distribution found**, the package may not publish a wheel compatible with your Python version/platform yet. Do not continue assuming that package is available offline. Consider using a supported Python release or adjusting the package list.

### Recommended: download for a specific target Python

If the computer that will use the wheels has a different Python version or platform, download compatible wheels explicitly. For example, for 64-bit Windows and CPython 3.12:

```bat
python -m pip download --only-binary=:all: --dest D:\Python_Offline_Setup\packages\wheels --platform win_amd64 --implementation cp --python-version 312 --abi cp312 opencv-python numpy pillow
```

Repeat with the other required packages. Cross-version downloads can be tricky because some dependencies use platform-specific or Python-version-specific wheels. The safest method is to run `pip download` using the same Python version and platform as the offline target computer.

## 4. Test offline installation before using the GUI

1. Disconnect from the internet.
2. Create and activate a test environment:

```bat
python -m venv D:\Projects\Offline_Test\venv
D:\Projects\Offline_Test\venv\Scripts\activate
```

3. Install from the local wheel folder only:

```bat
python -m pip install --no-index --find-links="D:\Python_Offline_Setup\packages\wheels" opencv-python numpy pillow
```

4. Verify imports:

```bat
python -c "import cv2, numpy, PIL; print('OpenCV:', cv2.__version__); print('NumPy:', numpy.__version__); print('Pillow:', PIL.__version__)"
```

5. Run `deactivate` when finished.

The `--no-index` option prevents pip from querying the package index. `--find-links` tells pip where to look for local distributions.

## 5. Configure the project creator

Open `project_creator_gui.py` and edit the configuration constants near the top if you want different folders:

```python
BASE_DIR = Path(r"D:\Python_Offline_Setup")
PROJECTS_DIR = Path(r"D:\Projects")
```

Copy the `templates` folder into the configured `BASE_DIR`.

### Included package profiles

| Profile | Packages |
|---|---|
| OpenCV | `opencv-python`, `numpy`, `pillow` |
| Machine Vision | OpenCV, NumPy, Pillow, SciPy |
| GUI Development | PySide6 |
| Data Science | NumPy, Pandas, Matplotlib, SciPy, Scikit-learn |
| Development Tools | Pytest, Requests, PyYAML, tqdm |
| Full Package Set | Combined set listed in `templates/full.txt` |

You can edit each `.txt` file. Use one pip package name per line. Lines beginning with `#` are ignored. Make sure every listed package and its dependencies exist in the local wheel folder.

The GUI supports selecting multiple profiles. Duplicate package names are removed before installation.

## 6. Launch the application

Double-click `create_project.bat`, or run:

```bat
python project_creator_gui.py
```

In the window:

1. Enter a project name.
2. Enter the parent folder where the project should be created.
3. Select one or more package profiles.
4. Click **CREATE PROJECT**.
5. Read the status log. A project is successful only if the application reports completion.

The program refuses to overwrite an existing project folder.

## 7. Open and run a created project

For a project named `Vision_Test` created under `D:\Projects`:

```bat
D:
cd D:\Projects\Vision_Test
venv\Scripts\activate
python main.py
```

To verify the installed packages:

```bat
python -m pip list
python -m pip check
python -c "import cv2, numpy, PIL, PySide6; print(cv2.__version__, numpy.__version__, PIL.__version__, PySide6.__version__)"
```

Exit the environment with:

```bat
deactivate
```

## Troubleshooting

### `python` is not recognized

Re-run the Python installer and enable **Add Python to PATH**, then open a new Command Prompt. You can also use the Python launcher (`py`) if it is installed.

### `No matching distribution found`

The wheel repository may not contain a compatible package. Check:
- Python version and implementation (for example, CPython).
- Windows architecture (normally 64-bit).
- Package version availability for that Python version.
- Whether all transitive dependencies were downloaded.

### Offline installation tries to access the internet

Check that the command includes `--no-index` and points to the correct local wheel directory with `--find-links`.

### `pip check` reports dependency conflicts

The selected package versions have incompatible requirements. Re-download a consistent set of versions into a clean wheel folder and test the profile again.

### The GUI opens but project creation fails

Read the status log. Common causes include a missing profile file, incorrect wheel folder path, an existing project folder, or a missing dependency wheel.

### Tkinter test

Run:

```bat
python -m tkinter
```

A small test window should open. If it does not, repair/reinstall the Python installation with Tcl/Tk support.

---

## Notes and limitations

- This version targets **Windows**. The activation path and virtual-environment executable use Windows conventions.
- The project creator itself uses Python's standard-library Tkinter; it does not need PySide6 to run.
- Package installation is performed in a background thread so the GUI can continue updating its status.
- The wheel repository must contain all packages and transitive dependencies needed by the selected profiles.
- This tool does not guarantee that arbitrary package combinations are compatible. `pip check` is included as a validation step.
- Do not commit virtual environments or large wheel collections to Git by default.

## Contributing

Issues and pull requests are welcome. Please include your Windows version, Python version, architecture, selected profile, and the relevant error output when reporting an installation problem.

## License

See [LICENSE](LICENSE).
