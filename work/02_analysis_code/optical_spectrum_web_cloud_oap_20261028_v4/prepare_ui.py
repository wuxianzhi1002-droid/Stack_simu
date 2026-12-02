"""Validate and publish the checked-in v4 UI assets into the local static folder."""
from pathlib import Path
import shutil
from settings import HERE
if __name__=='__main__':
    page=HERE/'static/index.html';script=HERE/'static_app.js';target=HERE/'static/app.js'
    if not page.is_file() or not script.is_file():raise FileNotFoundError('v4 page or script is missing')
    shutil.copy2(script,target)
    print('Synchronized editable v4 UI assets; no model or GPU work performed')
