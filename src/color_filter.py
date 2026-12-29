"""Day 34 - Real-Time Color Filter Application with Adjustable Parameters."""
from pathlib import Path
import re
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog

# OpenCV provides these functions and its error class through a compiled module.
import cv2
import numpy as np

IMAGES = Path(__file__).resolve().parents[1] / "images"
# OpenCV stores blue first, then green, then red.
TINTS = {"r": 2, "g": 1, "b": 0}
CHANGES = {"i": (2, 50), "down": (2, -50), "up": (1, 50),
           "left": (1, -50), "right": (0, 50), "d": (0, -50)}


def apply_filter(image, key):
    """Return a copy with one tint or channel adjustment applied."""
    result = image.copy()
    if key in TINTS:
        result[:] = 0
        result[:, :, TINTS[key]] = image[:, :, TINTS[key]]
    elif key in CHANGES:
        channel, change = CHANGES[key]
        # Use signed numbers so 255 + 50 stays bright instead of wrapping around.
        values = image[:, :, channel].astype(np.int16) + change
        result[:, :, channel] = np.clip(values, 0, 255)
    return result


def save_image(image, name, folder=IMAGES):
    """Write a new PNG without overwriting an existing file."""
    name = re.sub(r"(?i)\.png$", "", name.strip())
    name = re.sub(r"[^\w-]+", "_", name).strip("_-")[:80] or "filtered"
    if re.fullmatch(r"CON|PRN|AUX|NUL|COM[0-9]|LPT[0-9]", name, re.I):
        name = "photo_" + name
    folder.mkdir(exist_ok=True)
    # pylint: disable-next=no-member
    ok, data = cv2.imencode(".png", image)
    if not ok:
        raise OSError("Could not encode this image.")
    number = 1
    while True:
        suffix = "" if number == 1 else f"_{number}"
        path = folder / f"{name}{suffix}.png"
        try:
            with path.open("xb") as output:
                output.write(data.tobytes())
            return path
        except FileExistsError:
            number += 1


def preview(image):
    """Resize for display while keeping the original aspect ratio."""
    height, width = image.shape[:2]
    scale = min(430 / width, 340 / height, 1)
    size = (max(1, round(width * scale)), max(1, round(height * scale)))
    # pylint: disable-next=no-member
    small = cv2.resize(image, size, interpolation=cv2.INTER_AREA)
    # pylint: disable-next=no-member
    return tk.PhotoImage(data=cv2.imencode(".png", small)[1].tobytes())


class FilterApp:
    """Compare the original photo with the current edits."""

    def __init__(self, root):
        self.root = root
        self.image = None
        self.original = None
        self.dirty = False
        root.title("Day 34  |  Colour Studio")
        root.configure(bg="#121923", padx=24, pady=20)
        self.label("Colour Studio", 22, "#ffffff").grid(
            row=0, column=0, sticky="w")
        self.button("Open image   O", self.open_image).grid(
            row=0, column=1, sticky="e")
        self.views = []
        for col, title in enumerate(("ORIGINAL", "LIVE PREVIEW")):
            self.label(title, 10, "#72e1c3").grid(
                row=1, column=col, sticky="w", pady=10)
            box = tk.Frame(root, width=444, height=352, bg="#1e2938")
            box.grid(row=2, column=col, padx=(0, 10))
            view = tk.Label(box, bg="#1e2938", fg="#cfdae8",
                            text="Open a photo to begin")
            view.place(relx=0.5, rely=0.5, anchor="center")
            self.views.append(view)
        self.label("Tint    R  Red      G  Green      B  Blue", 12).grid(
            row=3, column=0, sticky="w", pady=14)
        self.label("Reset   0        Save   S        Quit   Q", 12).grid(
            row=3, column=1, sticky="w")
        keys = "Red   I  /  Down          Green   Up  /  Left          Blue   Right  /  D"
        self.label(keys + "     (+50 / -50)", 11).grid(
            row=4, column=0, columnspan=2, sticky="w")
        self.status = self.label("Choose a JPG or PNG file.", 10, "#72e1c3")
        self.status.grid(row=5, column=0, sticky="w", pady=(18, 0))
        self.button("Save PNG   S", self.save).grid(
            row=5, column=1, sticky="e", pady=(18, 0))
        root.bind("<KeyPress>", self.on_key)
        root.protocol("WM_DELETE_WINDOW", self.close)

    def label(self, text, size, color="#dae3ee"):
        """Create a label in the app's colour scheme."""
        return tk.Label(self.root, text=text, font=("Segoe UI", size, "bold"),
                        fg=color, bg="#121923")

    def button(self, text, command):
        """Create an action button."""
        return tk.Button(self.root, text=text, command=command, relief="flat",
                         bg="#72e1c3", fg="#121923", padx=16, pady=7,
                         font=("Segoe UI", 10, "bold"))

    def open_image(self):
        """Load a local photo after checking for unsaved edits."""
        if not self.can_leave():
            return
        filename = filedialog.askopenfilename(initialdir=IMAGES,
                                              filetypes=[("Images", "*.png *.jpg *.jpeg *.bmp *.webp")])
        if not filename:
            return
        try:
            data = np.fromfile(filename, np.uint8)
            # pylint: disable-next=no-member
            photo = cv2.imdecode(data, cv2.IMREAD_COLOR)
            if photo is None:
                raise ValueError("Choose a readable image.")
        # pylint: disable-next=catching-non-exception
        except (ValueError, OSError, cv2.error) as error:
            messagebox.showerror("Cannot open image", str(error))
            return
        self.original = photo
        self.image = photo.copy()
        self.dirty = False
        self.show(0, photo)
        self.show(1, self.image)
        self.status.config(text=Path(filename).name[:40])

    def show(self, index, image):
        """Keep the Tk image alive while it is displayed."""
        view = self.views[index]
        view.image = preview(image)
        view.config(image=view.image)

    def on_key(self, event):
        """Handle keyboard controls without modifying the original."""
        key = event.keysym.lower()
        if key == "q":
            self.close()
        elif key == "o":
            self.open_image()
        elif key == "s":
            self.save()
        elif self.original is not None and (key in TINTS or key in CHANGES or key == "0"):
            if key == "0":
                self.image = self.original.copy()
            else:
                # Edits build on each other, e.g. R followed by Up.
                self.image = apply_filter(self.image, key)
            self.dirty = True
            self.show(1, self.image)
            self.status.config(
                text=f"Last key: {key.upper()}    |    S to save")

    def save(self):
        """Ask for a filename and report whether saving succeeded."""
        if self.original is None:
            self.status.config(text="Open an image first.")
            return False
        name = simpledialog.askstring(
            "Save PNG", "Filename in images/", parent=self.root)
        if name is None:
            return False
        try:
            path = save_image(self.image, name)
        # pylint: disable-next=catching-non-exception
        except (OSError, cv2.error) as error:
            messagebox.showerror("Cannot save image", str(error))
            return False
        self.status.config(text="Saved: " + path.name[:40])
        self.dirty = False
        return True

    def can_leave(self):
        """Allow cancellation when a photo has unsaved changes."""
        if not self.dirty:
            return True
        choice = messagebox.askyesnocancel(
            "Unsaved edits", "Save your changes first?")
        return choice is False or (choice is True and self.save())

    def close(self):
        """Close the window only after checking for unsaved edits."""
        if self.can_leave():
            self.root.destroy()


if __name__ == "__main__":
    window = tk.Tk()
    FilterApp(window)
    window.mainloop()
