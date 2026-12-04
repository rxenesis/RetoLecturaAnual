"""Punto de entrada de la interfaz gráfica V2.9."""
import tkinter as tk
from tkinter import messagebox
from src.inicializacion import preparar_recursos
from src.configuracion import DIR_ASSETS


def main():
    root = tk.Tk()
    try:
        preparar_recursos()
        from src.gui.ventana import Ventana
        if (DIR_ASSETS / "icono.ico").is_file():
            try:
                root.iconbitmap(str(DIR_ASSETS / "icono.ico"))
            except tk.TclError:
                pass
        Ventana(root)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        messagebox.showerror('RetoLecturaAnual', str(exc), parent=root)
        root.destroy()
        return 1
    root.mainloop()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
