# Run the connected applications

Use Python 3.11 or newer with Tkinter available. From the repository root, run setup
once to create `integration/.venv` and install the monitoring dependencies:

```powershell
python integration/setup.py
```

Run setup again whenever `project b/requirements.txt` changes. It reuses the existing
environment and checks its installed packages.

Start the ADC window and monitoring dashboard:

```powershell
python integration/run.py
```

You can also run `integration/run.py` directly from your IDE. It automatically uses
the environment created by setup, regardless of the IDE's selected interpreter.
Close the ADC window to stop both applications.

`run.py` does not download packages or create an environment. If the environment
does not exist yet, it asks you to run `integration/setup.py` first.
