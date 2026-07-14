import tkinter as tk
from tkinter import filedialog
import subprocess, sys, os

def browse():
    p = filedialog.askopenfilename(filetypes=[("Text files","*.txt")])
    if p:
        e.delete(0,"end")
        e.insert(0,p)

def load_mem(work):
    m, s, h = bytearray(65536), 0, 0

    for l in open(os.path.join(work,"HTME.txt")):
        p = l.strip().split(".")

        if p[0] == "H":
            s = int(p[2],16)

        elif p[0] == "T":
            a, o = int(p[1],16), 0

            for c in p[3:]:
                for i in range(0,len(c),2):
                    m[a+o] = int(c[i:i+2],16)
                    o += 1

            h = max(h,a+o)

    mem.config(state="normal")
    mem.delete("1.0","end")

    mem.insert("end",f"Program start: {s:06X}\n\n")
    mem.insert("end","Addr     0  1  2  3  4  5  6  7  8  9  A  B  C  D  E  F\n")
    mem.insert("end","-"*70+"\n")

    for r in range(s,((h+15)//16)*16,16):
        mem.insert("end",
            f"{r:06X}   " +
            " ".join(f"{m[r+i]:02X}" for i in range(16)) + "\n"
        )

    mem.config(state="disabled")

def run():
    src = e.get().strip()
    if not src: return

    w = os.path.dirname(os.path.abspath(__file__))

    r = subprocess.run(
        [sys.executable, os.path.join(w,"proj_python.py"), src],
        cwd=w, capture_output=True, text=True
    )

    log.config(state="normal")
    log.delete("1.0","end")
    log.insert("end","Success" if r.returncode==0 else r.stdout+r.stderr)
    log.config(state="disabled")

    if r.returncode == 0:
        load_mem(w)

# GUI
root = tk.Tk()
root.title("SIC/XE Assembler")
root.geometry("1000x600")

tk.Label(root,text="Input File:").pack(anchor="w",padx=10,pady=5)

f = tk.Frame(root)
f.pack(fill="x",padx=10)

e = tk.Entry(f,width=60)
e.pack(side="left")

tk.Button(f,text="Browse",command=browse).pack(side="left",padx=5)
tk.Button(f,text="Assemble",command=run,bg="#E94560",fg="white").pack(side="left")

main = tk.Frame(root)
main.pack(fill="both",expand=True,padx=10,pady=5)

log = tk.Text(tk.LabelFrame(main,text="Console"),
bg="black",fg="#00FF88",width=30,state="disabled")
log.master.pack(side="left",fill="both",padx=5)
log.pack(fill="both",expand=True)

mem = tk.Text(tk.LabelFrame(main,text="Memory"),
bg="black",fg="#00FF88",state="disabled")
mem.master.pack(side="left",fill="both",expand=True,padx=5)
mem.pack(fill="both",expand=True)

root.mainloop()