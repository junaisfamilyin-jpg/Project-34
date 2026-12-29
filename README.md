# Colour Studio

Day 34 · Real-Time Color Filter Application with Adjustable Parameters

Open this folder in VS Code. With Python 3 and Tkinter installed, run these commands in the terminal.

```sh
python -m pip install -r requirements.txt
python src/color_filter.py
```

Press **O** to choose a photo. Try **R** and then **Up** to add green to a red tint.
Compare the preview with the original. Only the preview is scaled down.

| Action | Red | Green | Blue |
| --- | --- | --- | --- |
| Isolate channel | R | G | B |
| Increase by 50 | I | Up | Right |
| Decrease by 50 | Down | Left | D |

**0** restores the original. **S** saves a full-resolution PNG in the images folder.
Spaces and punctuation become underscores. Duplicate filenames receive a number.
**Q** closes the app after giving you a chance to save unsaved changes.

Based on the Codingal Fun with Filters class and project hints.
