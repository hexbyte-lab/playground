import tkinter as tk

from hand_tracking.hands import HandCamera
from interface.window import App

if __name__ == "__main__":
    root = tk.Tk()
    camera = HandCamera()
    App(root, camera)
    root.mainloop()
    camera.close()
