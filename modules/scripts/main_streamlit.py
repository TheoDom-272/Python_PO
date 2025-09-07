
import os, sys, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)) 

from modules.my_package.exceptions import DashBoardError

def run_streamlit():

    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    os.chdir(project_root)
    streamlit_script_path = os.path.join(project_root, 'modules', 'my_package', 'dashboard.py')

    from modules.my_package.exceptions import DashBoardError

    if not os.path.exists(streamlit_script_path):
        raise DashBoardError.LaunchStreamliteError(streamlit_script_path)

    command = ["streamlit", "run", streamlit_script_path]
    subprocess.run(command)

run_streamlit()
