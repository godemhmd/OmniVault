import subprocess
import os

DESKTOP = os.path.expanduser("~/Desktop")

def askopenfilename(initialdir=DESKTOP, title="Select File"):
    cmd = ["zenity", "--file-selection", f"--title={title}", f"--filename={initialdir}/"]
    res = subprocess.run(cmd, capture_output=True, text=True)
    return res.stdout.strip() if res.returncode == 0 else ""

def askopenfilenames(initialdir=DESKTOP, title="Select Files"):
    cmd = ["zenity", "--file-selection", "--multiple", "--separator=|", f"--title={title}", f"--filename={initialdir}/"]
    res = subprocess.run(cmd, capture_output=True, text=True)
    return tuple(res.stdout.strip().split("|")) if res.returncode == 0 and res.stdout.strip() else ()

def asksaveasfilename(initialdir=DESKTOP, title="Save File", defaultextension=""):
    cmd = ["zenity", "--file-selection", "--save", "--confirm-overwrite", f"--title={title}", f"--filename={initialdir}/output{defaultextension}"]
    res = subprocess.run(cmd, capture_output=True, text=True)
    path = res.stdout.strip() if res.returncode == 0 else ""
    if path and defaultextension and not path.endswith(defaultextension):
        path += defaultextension
    return path

def askdirectory(initialdir=DESKTOP, title="Select Folder"):
    cmd = ["zenity", "--file-selection", "--directory", f"--title={title}", f"--filename={initialdir}/"]
    res = subprocess.run(cmd, capture_output=True, text=True)
    return res.stdout.strip() if res.returncode == 0 else ""
