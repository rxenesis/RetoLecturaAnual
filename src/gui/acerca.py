"""Diálogo modal de identidad; ilustración vectorial sin archivos externos."""
import re
import math
import tkinter as tk
from src.metadata import APPNAME, VERSION, CODENAME, AUTHOR, RELEASE_DATE, DEDICATION, DESCRIPTION


def mostrar_acerca(root):
    bg, fg, gold = '#202020', '#eeeeee', '#b9a36b'
    dialog = tk.Toplevel(root)
    dialog.withdraw()
    nombre_visible = re.sub(r'(?<=[a-z])(?=[A-Z])', ' ', APPNAME)
    dialog.title(f'Acerca de {nombre_visible}')
    dialog.transient(root)
    dialog.configure(bg=bg)
    dialog.resizable(False, False)
    width = min(760, root.winfo_screenwidth() - 80)
    panel = tk.Frame(dialog, bg=bg, padx=24, pady=20)
    panel.pack(fill='both', expand=True)
    def label(text, size=11, style='normal', color=fg, pady=4):
        tk.Label(panel, text=text, bg=bg, fg=color, font=('Segoe UI', size, style),
                 wraplength=width-56, justify='center').pack(pady=pady)
    def separator():
        tk.Frame(panel, bg='#414141', height=1).pack(fill='x', pady=14)
    canvas = tk.Canvas(panel, width=180, height=110, bg=bg, highlightthickness=0)
    canvas.pack(pady=(0, 8))
    canvas.create_oval(53, 39, 123, 109, fill='#514b37', outline='')
    canvas.create_line(90, 106, 82, 76, 90, 37, smooth=True, fill='#82916c', width=2)
    canvas.create_line(88, 89, 63, 72, 47, 82, 68, 93, 88, 89, smooth=True, fill='#82916c', width=2)
    for i in range(24):
        a = i * math.tau / 24
        x, y = 90 + 32*math.cos(a), 37 + 32*math.sin(a)
        canvas.create_line(90, 37, x, y, fill='#bcb69e')
        canvas.create_oval(x-2, y-2, x+2, y+2, fill='#c8c2a9', outline='')
    canvas.create_oval(85, 32, 95, 42, fill='#b9a36b', outline='')
    for x,y in [(137,20),(155,8),(174,43)]:
        canvas.create_line(x-4,y+15,x,y,x-6,y-7,fill='#aaa994')
        canvas.create_line(x,y,x+5,y-7,fill='#aaa994')
    label(nombre_visible, 22, 'bold')
    label(CODENAME, 16, 'italic', gold)
    label(f'Versión {VERSION}', 11, color='#cccccc')
    separator()
    label(DESCRIPTION)
    if DEDICATION.strip():
        label(DEDICATION, 12, 'italic', pady=12)
    separator()
    label(AUTHOR, 11, 'bold')
    label('Desarrollado para servir.', 10, color='#cccccc')
    if RELEASE_DATE:
        label(RELEASE_DATE, 10)
    button = tk.Button(panel, text='Cerrar', command=dialog.destroy, bg='#282828', fg=fg,
                       activebackground='#414141', activeforeground=fg, relief='flat', padx=28, pady=7)
    button.pack(pady=(8,0))
    dialog.bind('<Escape>', lambda event: dialog.destroy())
    dialog.update_idletasks()
    w,h = dialog.winfo_reqwidth(), dialog.winfo_reqheight()
    x = max(0, min(root.winfo_rootx()+(root.winfo_width()-w)//2, root.winfo_screenwidth()-w))
    y = max(0, min(root.winfo_rooty()+(root.winfo_height()-h)//2, root.winfo_screenheight()-h))
    dialog.geometry(f'{w}x{h}+{x}+{y}')
    dialog.deiconify()
    dialog.wait_visibility()
    dialog.grab_set()
    button.focus_set()
    return dialog
