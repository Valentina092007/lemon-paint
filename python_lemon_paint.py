import tkinter as tk
import PIL as pl
from tkinter import ttk, messagebox, filedialog, simpledialog
from PIL import Image, ImageTk, ImageDraw
import threading

class LemonPaintApp:
    def __init__(self, master):
        self.master = master
        master.title("Lemon Paint")
        master.geometry("750x600")
        master.configure(bg="#D3D3D3")

        self.image = None       # PIL.Image reference
        self.tkimage = None     # Tkinter-compatible image
        self.draw = None        # PIL.ImageDraw object for drawing
        self.canvas_image_id = None
        self.drawing = False
        self.last_x, self.last_y = None, None
        self.undo_stack = []
        self.redo_stack = []

        # --- Buttons ---
        btn_height = 2

        self.upload_button   = tk.Button(master, text="Upload Image", height=btn_height, command=self.upload_image)
        self.save_button     = tk.Button(master, text="Save Edit", height=btn_height, command=self.save_image)
        self.rotate_button   = tk.Button(master, text="Rotate", height=btn_height, command=self.rotate_image)
        self.crop_button     = tk.Button(master, text="Crop", height=btn_height, command=self.crop_image)
        self.resize_button   = tk.Button(master, text="Resize", height=btn_height, command=self.resize_image)
        self.draw_button     = tk.Button(master, text="Draw", height=btn_height, command=self.toggle_draw)
        self.erase_button    = tk.Button(master, text="Erase", height=btn_height, command=self.erase)
        self.add_text_button = tk.Button(master, text="Add Text", height=btn_height, command=self.add_text)
        self.undo_button     = tk.Button(master, text="Undo", height=btn_height, command=self.undo)
        self.redo_button     = tk.Button(master, text="Redo", height=btn_height, command=self.redo)

        self.upload_button.place(x=10, y=10)
        self.save_button.place(x=100, y=10)
        self.rotate_button.place(x=190, y=10)
        self.crop_button.place(x=280, y=10)
        self.resize_button.place(x=370, y=10)
        self.draw_button.place(x=460, y=10)
        self.erase_button.place(x=550, y=10)
        self.add_text_button.place(x=640, y=10)
        self.undo_button.place(x=300, y=550)
        self.redo_button.place(x=400, y=550)

        # --- Canvas area ---
        self.canvas = tk.Canvas(master, bg="#808080", width=700, height=450)
        self.canvas.place(x=20, y=50)
        self.canvas.bind("<ButtonPress-1>", self.on_mouse_down)
        self.canvas.bind("<B1-Motion>", self.on_mouse_move)
        self.canvas.bind("<ButtonRelease-1>", self.on_mouse_up)

        self.is_drawing_mode = False
        self.is_erasing = False

        # --- Progress Bar area ---
        self.progressbar = ttk.Progressbar(master, orient='horizontal', length=700, mode='determinate')
        self.progressbar.place(x=20, y=520, height=20)
        self.progressbar['value'] = 0

    # --- Helper Functions ---
    def update_canvas_image(self):
        if self.image:
            self.tkimage = ImageTk.PhotoImage(self.image)
            if self.canvas_image_id:
                self.canvas.itemconfig(self.canvas_image_id, image=self.tkimage)
            else:
                self.canvas_image_id = self.canvas.create_image(0, 0, anchor='nw', image=self.tkimage)
            self.canvas.config(scrollregion=self.canvas.bbox(tk.ALL))

    def push_undo(self):
        if self.image:
            self.undo_stack.append(self.image.copy())
            self.redo_stack.clear()

    # --- Button Functions ---
    def upload_image(self):
        filename = filedialog.askopenfilename(
            title="Open Image",
            filetypes=[("Image files", "*.png;*.jpg;*.jpeg;*.bmp;*.gif"), ("All files", "*")])
        if not filename:
            return

        def load_image_thread():
            try:
                self.progressbar['value'] = 0
                self.master.update_idletasks()
                img = Image.open(filename)
                img.thumbnail((700, 450))
                self.image = img.convert("RGBA")
                self.draw = ImageDraw.Draw(self.image)
                self.undo_stack.clear()
                self.redo_stack.clear()
                self.progressbar['value'] = 100
                self.master.update_idletasks()
                self.update_canvas_image()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load image: {e}")

        threading.Thread(target=load_image_thread).start()

    def save_image(self):
        if not self.image:
            messagebox.showinfo("Info", "No image to save.")
            return
        save_path = filedialog.asksaveasfilename(defaultextension=".png",
                                                 filetypes=[("PNG Image", "*.png"), ("JPEG Image", "*.jpg;*.jpeg"), ("BMP", "*.bmp")])
        if save_path:
            try:
                self.image.save(save_path)
                messagebox.showinfo("Success", f"Image saved successfully at {save_path}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save image: {e}")

    def rotate_image(self):
        if not self.image:
            messagebox.showinfo("Info", "No image to rotate.")
            return
        self.push_undo()
        self.image = self.image.rotate(-90, expand=True)
        self.draw = ImageDraw.Draw(self.image)
        self.update_canvas_image()

    def crop_image(self):
        if not self.image:
            messagebox.showinfo("Info", "No image to crop.")
            return
        self.push_undo()
        w, h = self.image.size
        new_box = (w//4, h//4, 3*w//4, 3*h//4)
        self.image = self.image.crop(new_box)
        self.draw = ImageDraw.Draw(self.image)
        self.update_canvas_image()

    def resize_image(self):
        if not self.image:
            messagebox.showinfo("Info", "No image to resize.")
            return
        self.push_undo()
        w, h = self.image.size
        self.image = self.image.resize((w//2, h//2))
        self.draw = ImageDraw.Draw(self.image)
        self.update_canvas_image()

    def toggle_draw(self):
        self.is_drawing_mode = not self.is_drawing_mode
        state = "enabled" if self.is_drawing_mode else "disabled"
        messagebox.showinfo("Draw Mode", f"Draw mode {state}")
        if self.is_drawing_mode:
            self.is_erasing = False

    def erase(self):
        if not self.image:
            messagebox.showinfo("Info", "No image loaded to erase.")
            return
        self.is_erasing = True
        self.is_drawing_mode = False
        messagebox.showinfo("Erase Mode", "Erase mode enabled")

    def add_text(self):
        if not self.image:
            messagebox.showinfo("Info", "Load an image first.")
            return
        text = simpledialog.askstring("Add Text", "Enter text to add on image:")
        if text:
            self.push_undo()
            w, h = self.image.size
            self.draw.text((w//4, h//4), text, fill="black")
            self.update_canvas_image()

    def undo(self):
        if not self.undo_stack:
            messagebox.showinfo("Undo", "No actions to undo.")
            return
        self.redo_stack.append(self.image.copy())
        self.image = self.undo_stack.pop()
        self.draw = ImageDraw.Draw(self.image)
        self.update_canvas_image()

    def redo(self):
        if not self.redo_stack:
            messagebox.showinfo("Redo", "No actions to redo.")
            return
        self.undo_stack.append(self.image.copy())
        self.image = self.redo_stack.pop()
        self.draw = ImageDraw.Draw(self.image)
        self.update_canvas_image()

    # --- Canvas Drawing ---

    def on_mouse_down(self, event):
        if not self.image:
            return
        if self.is_drawing_mode or self.is_erasing:
            self.drawing = True
            self.last_x, self.last_y = event.x, event.y
            self.push_undo()

    def on_mouse_move(self, event):
        if not self.drawing or not self.image:
            return
        x, y = event.x, event.y
        if self.is_drawing_mode:
            self.draw.line([self.last_x, self.last_y, x, y], fill='black', width=3)
            self.last_x, self.last_y = x, y
            self.update_canvas_image()
        elif self.is_erasing:
            erase_width = 10
            self.draw.line([self.last_x, self.last_y, x, y], fill='white', width=erase_width)
            self.last_x, self.last_y = x, y
            self.update_canvas_image()

    def on_mouse_up(self, event):
        if self.drawing:
            self.drawing = False
            self.last_x, self.last_y = None, None

if __name__ == '__main__':
    root = tk.Tk()
    app = LemonPaintApp(root)
    root.mainloop()
