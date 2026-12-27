"""Command-line entry point for the Streamlit GUI."""
import argparse
from importlib import import_module, metadata
from pathlib import Path
import platform
from subprocess import run
import sys
from threading import Thread

import multinmrfit


def get_last_version():
    """Best-effort, time-limited update check; never block GUI startup."""
    try:
        import requests
        from multinmrfit._paths import version_cache_path

        response = requests.get('https://pypi.org/pypi/multinmrfit/json', timeout=(2, 3))
        response.raise_for_status()
        latest_version = response.json()['info']['version']
        cache = version_cache_path()
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_text(latest_version, encoding='utf-8')
    except Exception:
        pass  # The application does not require network or cache access.


def diagnose():
    """Report the actual interpreter, installed versions and import failures."""
    print(f"MultiNMRFit {multinmrfit.__version__}")
    print(f"Python {platform.python_version()} ({sys.executable})")
    print(f"Platform {platform.platform()}")
    failed = False
    for distribution, module in (
        ('numpy', 'numpy'), ('pandas', 'pandas'), ('scipy', 'scipy'),
        ('nmrglue', 'nmrglue'), ('plotly', 'plotly'), ('streamlit', 'streamlit'),
        ('sess-i', 'sess_i.base.main'), ('pyarrow', 'pyarrow'),
        ('jinja2', 'jinja2'), ('requests', 'requests'),
        ('packaging', 'packaging'), ('platformdirs', 'platformdirs'),
    ):
        try:
            version = metadata.version(distribution)
            import_module(module)
            print(f"{distribution}: {version}")
        except Exception as exc:
            failed = True
            print(f"{distribution}: ERROR: {type(exc).__name__}: {exc}")
    try:
        from multinmrfit.base.io import IoHandler
        from multinmrfit.base.process import Process
        from multinmrfit.base.spectrum import Spectrum
        print("Signal models: " + ", ".join(IoHandler.get_models()))
    except Exception as exc:
        failed = True
        print(f"MultiNMRFit core: ERROR: {type(exc).__name__}: {exc}")
    if failed:
        print("Run 'python -m pip check' and see the installation FAQ.")
    return int(failed)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--version', action='version', version=multinmrfit.__version__)
    parser.add_argument('--diagnose', action='store_true', help='check dependencies and imports without starting the GUI')
    args, streamlit_args = parser.parse_known_args(argv)
    if args.diagnose:
        return diagnose()

    Thread(target=get_last_version, daemon=True).start()
    path_to_app = Path(multinmrfit.__file__).parent / "ui" / "01_Inputs_&_Outputs.py"
    # Launch Streamlit from the interpreter that installed MultiNMRFit, not PATH.
    try:
        return run([sys.executable, "-m", "streamlit", "run", str(path_to_app),
                    "--server.maxUploadSize", "4096", *streamlit_args]).returncode
    except KeyboardInterrupt:
        return 130


if __name__ == '__main__':
    sys.exit(main())
