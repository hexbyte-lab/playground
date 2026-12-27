import sys
import tkinter as tk

from interface.window import App

if __name__ == "__main__":
    root = tk.Tk()
    App(root, sys.argv[1] if len(sys.argv) > 1 else None)
    root.mainloop()
