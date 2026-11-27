import tkinter as tk
from tkinter import simpledialog, messagebox, filedialog, colorchooser, font
import os
import shutil
import sys
import io
import subprocess
from PIL import Image, ImageTk
import random
import time
from datetime import datetime
import psutil


class DesktopApp:
    def __init__(self, root):
        self.root = root
        self.root.title("My Python OS Desktop")

        # Define working directory before loading settings
        self.working_directory = os.path.join(os.getcwd(), 'MyPythonOS')
        self.current_directory = self.working_directory

        # Ensure essential directories exist before loading settings
        os.makedirs(os.path.join(self.working_directory, 'System'), exist_ok=True)
        os.makedirs(os.path.join(self.working_directory, 'Home'), exist_ok=True)

        # Reminder messages
        self.reminder_messages = [
            "Friendly reminder: You're doing great!",
            "Don't forget to save your work!",
            "Remember to blink occasionally!",
            "Hydration check: Have you had water recently?",
            "Stretch break time! Your back will thank you.",
            "Pro tip: Ctrl+S is your best friend!",
            "This is not a real OS... or is it? 🤔",
            "Did you know: This was made with Python!",
            "Warning: Excessive coding may cause awesomeness.",
            "Just checking: Are you having fun yet?"
        ]

        # Load settings
        self.load_settings()

        # Initialize variables that depend on loaded settings
        # Fullscreen mode variable
        self.fullscreen_var = tk.BooleanVar(value=self.is_fullscreen)
        self.reminder_var = tk.BooleanVar(value=self.show_reminders)
        self.bouncing_image_enabled_var = tk.BooleanVar(value=self.bouncing_image_enabled)

        # Configure root window
        self.root.geometry(f"{self.screen_width}x{self.screen_height}")
        self.root.resizable(False, False)

        # Set fullscreen mode if enabled
        if self.is_fullscreen:
            self.root.attributes('-fullscreen', True)
        else:
            self.root.attributes('-fullscreen', False)

        # Initialize background
        self.background_label = None
        self.init_background()
        
        # UI Element Collections for shared updates
        self.clock_labels = []
        self.battery_labels = [] # List of labels or functions to update
        self.battery_canvases = [] # List of tuples (canvas, width, height)

        self.icons = []
        self.remove_icon_mode = False

        # Icon placement configuration
        self.icon_width = 80
        self.icon_height = 80
        self.icon_padding_x = 20
        self.icon_padding_y = 20
        self.icons_per_row = 10

        # Setup fonts AFTER loading settings
        self.setup_fonts()

        # Load icons and create toolbar
        self.load_icons()
        self.create_toolbar()

        # Bind right-click to show context menu
        self.root.bind("<Button-3>", self.show_context_menu)

        # Bind F11 to toggle fullscreen
        self.root.bind("<F11>", self.toggle_fullscreen)
        # Bind Escape to exit fullscreen if needed
        self.root.bind("<Escape>", self.exit_fullscreen)

        # Start the reminder system
        self.start_reminders()

        # Check for Lock Screen on startup
        if self.pin:
            self.root.after(100, self.show_lock_screen)

    def setup_fonts(self):
        """Setup fonts for the entire application based on settings"""
        # Check if custom font is available
        available_fonts = font.families()

        # Default to Ubuntu if not specified
        if not hasattr(self, 'custom_font_name'):
            self.custom_font_name = "Ubuntu"

        # Check if the font exists
        if self.custom_font_name in available_fonts:
            self.font_family = self.custom_font_name
            print(f"✓ Using custom font: {self.font_family}")
        else:
            # Fallback fonts in order of preference
            fallback_fonts = ["Segoe UI", "Arial", "Helvetica", "TkDefaultFont"]
            for fallback in fallback_fonts:
                if fallback in available_fonts:
                    self.font_family = fallback
                    print(f"⚠ Custom font '{self.custom_font_name}' not found. Using fallback: {self.font_family}")
                    break

        # Define all font sizes
        self.font_normal = (self.font_family, 12)
        self.font_small = (self.font_family, 10)
        self.font_large = (self.font_family, 14)
        self.font_title = (self.font_family, 18, "bold")
        self.font_button = (self.font_family, 11, "bold")
        self.font_menu = (self.font_family, 11)

    def start_reminders(self):
        """Start showing random reminders every 120 seconds."""
        self.show_reminder()
        self.root.after(120000, self.start_reminders)  # 120,000 ms = 120 seconds

    def show_reminder(self):
        """Show a random reminder message."""
        if not self.reminder_var.get():
            return

        message = random.choice(self.reminder_messages)
        # Create a non-modal toplevel window
        reminder_window = tk.Toplevel(self.root)
        reminder_window.title("Friendly Reminder")
        reminder_window.geometry("400x100")
        reminder_window.attributes('-topmost', True)

        # Position near the bottom right
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        reminder_window.geometry(f"+{screen_width - 420}+{screen_height - 150}")

        tk.Label(reminder_window, text=message, font=self.font_normal).pack(pady=20)
        tk.Button(reminder_window, text="OK", font=self.font_button, command=reminder_window.destroy).pack(pady=5)

        # Auto-close after 60 seconds if not manually closed
        reminder_window.after(60000, reminder_window.destroy)

    def load_settings(self):
        """Load settings from a file or set defaults."""
        settings_file = os.path.join(self.working_directory, 'System', 'settings.txt')

        # Set default values
        self.screen_width = 800
        self.screen_height = 600
        self.is_fullscreen = False
        self.background_color = "lightblue"
        self.background_image_path = None

        self.custom_font_name = "Ubuntu"  # Default font
        self.pin = None  # PIN for lockscreen
        self.show_reminders = True

        # Bouncing Image defaults
        self.bouncing_image_enabled = False
        self.bouncing_image_path = None
        self.bouncing_image_speed = 5
        self.bouncing_image_size = 100

        if os.path.exists(settings_file):
            with open(settings_file, 'r') as f:
                for line in f:
                    if '=' in line:
                        key, value = line.strip().split('=', 1)
                        print(f"Loaded setting: {key} = {value}")

                        if key == 'screen_width':
                            self.screen_width = int(value)
                        elif key == 'screen_height':
                            self.screen_height = int(value)
                        elif key == 'is_fullscreen':
                            self.is_fullscreen = value == 'True'
                        elif key == 'background_color':
                            self.background_color = value
                        elif key == 'background_image_path':
                            # Handle 'None' string
                            self.background_image_path = value if value != 'None' else None
                        elif key == 'custom_font_name':
                            self.custom_font_name = value

                        elif key == 'pin':
                            self.pin = value if value != 'None' else None
                        elif key == 'show_reminders':
                            self.show_reminders = value == 'True'
                        elif key == 'bouncing_image_enabled':
                            self.bouncing_image_enabled = value == 'True'
                        elif key == 'bouncing_image_path':
                            self.bouncing_image_path = value if value != 'None' else None
                        elif key == 'bouncing_image_speed':
                            self.bouncing_image_speed = int(value)
                        elif key == 'bouncing_image_size':
                            self.bouncing_image_size = int(value)

    def save_settings(self):
        """Save settings to a file."""
        settings_file = os.path.join(self.working_directory, 'System', 'settings.txt')
        with open(settings_file, 'w') as f:
            f.write(f"screen_width={self.root.winfo_width()}\n")
            f.write(f"screen_height={self.root.winfo_height()}\n")
            f.write(f"is_fullscreen={self.fullscreen_var.get()}\n")
            f.write(f"background_color={self.background_color}\n")
            f.write(f"background_image_path={self.background_image_path}\n")
            f.write(f"custom_font_name={self.custom_font_name}\n")
            f.write(f"pin={self.pin}\n")
            if hasattr(self, 'reminder_var'):
                f.write(f"show_reminders={self.reminder_var.get()}\n")
            else:
                f.write(f"show_reminders={self.show_reminders}\n")

            f.write(f"bouncing_image_enabled={self.bouncing_image_enabled_var.get() if hasattr(self, 'bouncing_image_enabled_var') else self.bouncing_image_enabled}\n")
            f.write(f"bouncing_image_path={self.bouncing_image_path}\n")
            f.write(f"bouncing_image_speed={self.bouncing_image_speed}\n")
            f.write(f"bouncing_image_size={self.bouncing_image_size}\n")

    def init_background(self):
        """Initialize the desktop background."""
        # Create a Frame to hold the background
        self.desktop_frame = tk.Frame(self.root, width=self.screen_width, height=self.screen_height)
        self.desktop_frame.place(x=0, y=0, relwidth=1, relheight=1)

        print(f"Background image path: {self.background_image_path}")  # Debug print

        if self.background_image_path and os.path.exists(self.background_image_path):
            # Load and set background image
            self.set_background_image(self.background_image_path)
        else:
            print(f"Background image not set or not found. Using background color: {self.background_color}")
            # Set background color
            self.desktop_frame.configure(bg=self.background_color)

    def set_background_color(self, color):
        """Set the desktop background color."""
        self.background_color = color
        self.desktop_frame.configure(bg=color)
        self.background_image_path = None  # Remove any background image
        self.save_settings()

    def set_background_image(self, image_path):
        """Set the desktop background image."""
        try:
            # Use the stored screen dimensions
            width = self.screen_width
            height = self.screen_height
            print(f"Using screen dimensions for background image: width={width}, height={height}")

            # Convert to absolute path
            self.background_image_path = os.path.abspath(image_path)
            print(f"Attempting to open background image at: {self.background_image_path}")  # Debug print
            image = Image.open(self.background_image_path)
            image = image.resize((width, height), Image.LANCZOS)
            self.background_image = ImageTk.PhotoImage(image)
            if self.background_label:
                self.background_label.destroy()
            self.background_label = tk.Label(self.desktop_frame, image=self.background_image)
            self.background_label.place(x=0, y=0, relwidth=1, relheight=1)
            self.background_label.lower()  # Ensure background is behind icons
            self.save_settings()
        except Exception as e:
            print(f"Error setting background image: {e}")
            messagebox.showerror("Background Image Error", f"Failed to set background image: {e}")
            # Revert to background color
            if self.background_label:
                self.background_label.destroy()
                self.background_label = None
            self.background_image_path = None
            self.desktop_frame.configure(bg=self.background_color)
            self.save_settings()

    def create_toolbar(self):
        """Create the toolbar with various application buttons."""
        toolbar = tk.Frame(self.root, bg="gray8", height=40)
        toolbar.pack(side=tk.BOTTOM, fill=tk.X)

        settings_button = tk.Button(toolbar, text="Settings", font=self.font_button, command=self.open_settings)
        settings_button.pack(side=tk.LEFT, padx=5, pady=5)

        customize_button = tk.Button(toolbar, text="Customize", font=self.font_button, command=self.open_customize)
        customize_button.pack(side=tk.LEFT, padx=5, pady=5)

        explorer_button = tk.Button(toolbar, text="File Explorer", font=self.font_button, command=self.open_explorer)
        explorer_button.pack(side=tk.LEFT, padx=5, pady=5)

        terminal_button = tk.Button(toolbar, text="Terminal", font=self.font_button, command=self.open_terminal)
        terminal_button.pack(side=tk.LEFT, padx=5, pady=5)

        text_editor_button = tk.Button(toolbar, text="Text Editor", font=self.font_button,
                                       command=self.open_text_editor)
        text_editor_button.pack(side=tk.LEFT, padx=5, pady=5)

        # Right side items
        self.power_button = tk.Button(toolbar, text="Power", font=self.font_button, command=self.show_power_menu,
                                      bg="red", fg="white")
        self.power_button.pack(side=tk.RIGHT, padx=5, pady=5)

        self.clock_label = tk.Label(toolbar, text="", font=self.font_normal, bg="gray8", fg="white")
        self.clock_labels.append(self.clock_label)
        self.clock_label.pack(side=tk.RIGHT, padx=10, pady=5)

        # Battery Indicator (Canvas + Label)
        self.battery_frame = tk.Frame(toolbar, bg="gray8")
        self.battery_frame.pack(side=tk.RIGHT, padx=5, pady=5)

        self.battery_canvas = tk.Canvas(self.battery_frame, width=40, height=20, bg="gray8", highlightthickness=0)
        self.battery_canvas.pack(side=tk.LEFT)
        self.battery_canvases.append((self.battery_canvas, 40, 20)) # Added to shared list

        self.battery_label = tk.Label(self.battery_frame, text="", font=self.font_small, bg="gray8", fg="white")
        self.battery_labels.append(self.battery_label) # Added to shared list
        self.battery_label.pack(side=tk.LEFT, padx=(2, 0))

        self.update_clock()
        self.update_battery()

    def add_icon(self, path, name, color, image_path=None):
        """Add an icon to the desktop."""
        index = len(self.icons)
        x = self.icon_padding_x + (index % self.icons_per_row) * (self.icon_width + self.icon_padding_x)
        y = self.icon_padding_y + (index // self.icons_per_row) * (self.icon_height + self.icon_padding_y)

        icon_frame = tk.Frame(self.desktop_frame, bg=color if not image_path else self.background_color,
                              width=self.icon_width, height=self.icon_height)
        # If image icon, make frame transparent-ish (match bg) or just rely on image covering it.
        # Actually tk.Frame cannot be transparent. If image_path exists, we might want the bg to match desktop or be invisible.
        # For simplicity, if image_path, we rely on the label displaying the image.
        
        icon_frame.pack_propagate(False)
        icon_frame.place(x=x, y=y)

        if image_path and os.path.exists(image_path):
            try:
                img = Image.open(image_path)
                img = img.resize((self.icon_width, self.icon_height), Image.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                
                # We need to keep a reference to the image so it doesn't get garbage collected
                icon_label = tk.Label(icon_frame, image=photo, bg=self.background_color)
                icon_label.image = photo 
            except Exception as e:
                print(f"Error loading icon image: {e}")
                # Fallback to text/color
                icon_label = tk.Label(icon_frame, text=name, bg=color, fg="white", font=self.font_small)
        else:
            icon_label = tk.Label(icon_frame, text=name, bg=color, fg="white", font=self.font_small)

        icon_label.pack(fill=tk.BOTH, expand=True)

        # Bind events
        icon_frame.bind("<Button-1>", lambda event, frame=icon_frame: self.icon_clicked(event, frame))
        icon_label.bind("<Button-1>", lambda event, frame=icon_frame: self.icon_clicked(event, frame))

        # Store the icon data
        self.icons.append((icon_frame, path, name, color, image_path))

    def reposition_icons(self):
        """Rearrange icons in a grid layout."""
        for index, icon_data in enumerate(self.icons):
            icon_frame = icon_data[0] # First element is the frame
            x = self.icon_padding_x + (index % self.icons_per_row) * (self.icon_width + self.icon_padding_x)
            y = self.icon_padding_y + (index // self.icons_per_row) * (self.icon_height + self.icon_padding_y)
            icon_frame.place_configure(x=x, y=y)

    def save_icons(self):
        """Save the icons' data to a file."""
        # Unpack up to 5 elements, handling cases where image_path might be missing in old runtime data (though init fixes it)
        icon_data = []
        for icon in self.icons:
            if len(icon) == 5:
                # frame, path, name, color, image_path
                frame, path, name, color, image_path = icon
            else:
                # fallback for legacy structure references
                frame, path, name, color = icon
                image_path = None
            
            icon_data.append((path, name, color, image_path))

        icons_file = os.path.join(self.working_directory, 'System', 'icons.txt')
        with open(icons_file, 'w', encoding='utf-8') as f:
            for item in icon_data:
                # Convert None to string 'None' for saving
                safe_item = [str(element).replace(',', '%2C') if element is not None else 'None' for element in item]
                f.write(','.join(safe_item) + '\n')

    def load_icons(self):
        """Load the icons' data from a file."""
        icons_file = os.path.join(self.working_directory, 'System', 'icons.txt')
        if os.path.exists(icons_file):
            with open(icons_file, 'r', encoding='utf-8') as f:
                for line in f:
                    fields = [field.replace('%2C', ',') for field in line.strip().split(',')]
                    
                    path = name = color = image_path = None
                    
                    if len(fields) == 3:
                        path, name, color = fields
                        image_path = None
                    elif len(fields) == 4:
                        path, name, color, image_path_str = fields
                        image_path = image_path_str if image_path_str != 'None' else None
                    
                    if path and name:
                        self.add_icon(path, name, color, image_path)
        self.reposition_icons()

    def show_context_menu(self, event):
        """Show context menu on right-click."""
        # Disable if lock screen is active
        if hasattr(self, 'lock_screen_frame') and self.lock_screen_frame.winfo_exists():
            return

        context_menu = tk.Menu(self.root, tearoff=0, font=self.font_menu)
        context_menu.add_command(label="Add Icon", font=self.font_menu, command=self.prompt_add_icon)
        context_menu.add_command(label="Remove Icons", font=self.font_menu, command=self.enable_remove_icon_mode)
        context_menu.post(event.x_root, event.y_root)

    def prompt_add_icon(self):
        """Prompt the user to add a new icon with custom font dialog."""
        path = filedialog.askopenfilename(title="Select File or App", initialdir=self.working_directory)
        if path:
            # Use custom dialog for icon name input
            icon_name = self.custom_input_dialog("Icon Name", "Enter icon name:")
            if icon_name:
                # Ask context logic: "Legacy (Color+Text)" or "New (Image)"
                # We can use a makeshift dialog or askyesno
                use_image = messagebox.askyesno("Icon Style", "Do you want to use a Custom Image for this icon?\n\nYes: Select an image file.\nNo: Pick a background color.")
                
                if use_image:
                    image_path = filedialog.askopenfilename(title="Select Icon Image", 
                                                            filetypes=[("Image Files", "*.png;*.jpg;*.jpeg;*.ico;*.bmp")])
                    if image_path:
                        # For image icons, color defaults to standard or ignored
                        self.add_icon(path, icon_name, "gray", image_path)
                        self.save_icons()
                else:
                    # Legacy Color Picker
                    color = colorchooser.askcolor(title="Choose Icon Color")[1]
                    if color:
                        self.add_icon(path, icon_name, color, None)
                        self.save_icons()

    def custom_input_dialog(self, title, prompt):
        """Custom input dialog with custom font support."""
        dialog = tk.Toplevel(self.root)
        dialog.title(title)
        dialog.geometry("400x150")
        dialog.attributes('-topmost', True)
        dialog.transient(self.root)  # Set to be on top of the main window
        dialog.grab_set()  # Make the dialog modal

        # Center the dialog
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (400 // 2)
        y = (dialog.winfo_screenheight() // 2) - (150 // 2)
        dialog.geometry(f"+{x}+{y}")

        result = None

        def on_ok():
            nonlocal result
            result = entry.get()
            dialog.destroy()

        def on_cancel():
            nonlocal result
            result = None
            dialog.destroy()

        # Prompt label
        tk.Label(dialog, text=prompt, font=self.font_normal, wraplength=380).pack(pady=10)

        # Entry field
        entry = tk.Entry(dialog, font=self.font_normal, width=40)
        entry.pack(pady=10)
        entry.focus()

        # Buttons
        button_frame = tk.Frame(dialog)
        button_frame.pack(pady=10)

        tk.Button(button_frame, text="OK", font=self.font_button, command=on_ok, width=10).pack(side=tk.LEFT, padx=10)
        tk.Button(button_frame, text="Cancel", font=self.font_button, command=on_cancel, width=10).pack(side=tk.LEFT,
                                                                                                        padx=10)

        # Bind Enter key to OK
        entry.bind('<Return>', lambda e: on_ok())
        # Bind Escape key to Cancel
        dialog.bind('<Escape>', lambda e: on_cancel())

        # Wait for dialog to close
        dialog.wait_window()

        return result

    def enable_remove_icon_mode(self):
        """Enable icon removal mode."""
        response = messagebox.askokcancel(
            "Remove Icons",
            "You are about to enter icon removal mode.\n"
            "Click on icons to remove them.\n"
            "Press Esc to exit removal mode."
        )
        if response:
            self.remove_icon_mode = True
            self.root.bind('<Escape>', self.exit_remove_icon_mode)

    def exit_remove_icon_mode(self, event=None):
        """Exit icon removal mode."""
        self.remove_icon_mode = False
        self.root.unbind('<Escape>')

    def icon_clicked(self, event, icon_frame):
        """Handle icon click events."""
        # Find the icon data based on the frame
        for icon in self.icons:
            if icon[0] == icon_frame:
                path = icon[1]
                break
        else:
            return  # Icon not found

        if self.remove_icon_mode:
            # Remove the icon
            icon_frame.destroy()
            self.icons = [icon for icon in self.icons if icon[0] != icon_frame]
            self.save_icons()
            self.reposition_icons()
        else:
            # Open the icon
            self.open_icon(path)

    def open_icon(self, path):
        """Open the file or app associated with an icon."""
        if not os.path.exists(path):
            messagebox.showerror("File Not Found", f"The file '{path}' does not exist.")
            return

        extension = os.path.splitext(path)[1].lower()
        if extension in ['.exe', '.py']:
            response = messagebox.askyesno("Execute File", f"Do you want to execute '{os.path.basename(path)}'?")
            if response:
                self.execute_app(path)
            else:
                # Optionally, open in text editor
                self.open_text_editor(file_path=path)
        elif extension in ['.txt', '.md', '.csv', '.json']:
            # Open these file types in the text editor
            self.open_text_editor(file_path=path)
        else:
            # Optionally, open with default application
            try:
                os.startfile(path)
            except AttributeError:
                subprocess.Popen(['open', path])  # For macOS
                # subprocess.Popen(['xdg-open', path])  # For Linux
            except Exception as e:
                messagebox.showerror("Error", f"Cannot open '{os.path.basename(path)}': {e}")

    def execute_app(self, path):
        """Execute a Python script or application."""
        try:
            extension = os.path.splitext(path)[1].lower()
            if extension == '.py':
                # Try different approaches
                success = self.try_execute_python(path)
                if not success:
                    messagebox.showerror(
                        "Execution Failed",
                        "Could not execute Python script.\n\n"
                        "Possible reasons:\n"
                        "• Python is not installed\n"
                        "• Python is not in PATH\n"
                        "• File association not set\n\n"
                        "Please install Python or set file associations for .py files."
                    )
            else:
                # Execute other applications directly
                if os.name == 'nt':
                    startupinfo = subprocess.STARTUPINFO()
                    startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                    startupinfo.wShowWindow = 0
                    subprocess.Popen([path], cwd=os.path.dirname(path), startupinfo=startupinfo)
                else:
                    subprocess.Popen([path], cwd=os.path.dirname(path))
        except Exception as e:
            messagebox.showerror("Execution Error", f"Failed to execute app: {e}")

    def try_execute_python(self, path):
        """Try different methods to execute Python script."""
        methods = [
            self._try_python_command,
            self._try_windows_assoc,
            self._try_unix_shebang
        ]

        for method in methods:
            if method(path):
                return True
        return False

    def _try_python_command(self, path):
        """Try using python command."""
        commands = ['python', 'python3', 'py'] if os.name == 'nt' else ['python3', 'python']

        for cmd in commands:
            try:
                if os.name == 'nt':
                    startupinfo = subprocess.STARTUPINFO()
                    startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                    startupinfo.wShowWindow = 0
                    process = subprocess.Popen([cmd, path],
                                               cwd=os.path.dirname(path),
                                               startupinfo=startupinfo,
                                               stdout=subprocess.DEVNULL,
                                               stderr=subprocess.DEVNULL)
                else:
                    process = subprocess.Popen([cmd, path],
                                               cwd=os.path.dirname(path),
                                               stdout=subprocess.DEVNULL,
                                               stderr=subprocess.DEVNULL)
                return process.poll() is None
            except:
                continue
        return False

    def _try_windows_assoc(self, path):
        """Try using Windows file association."""
        if os.name == 'nt':
            try:
                os.startfile(path)
                return True
            except:
                pass
        return False

    def _try_unix_shebang(self, path):
        """Try making executable and using shebang (Unix)."""
        if os.name != 'nt':
            try:
                # Make file executable
                os.chmod(path, os.stat(path).st_mode | 0o111)
                # Execute directly (uses shebang)
                subprocess.Popen([path],
                                 cwd=os.path.dirname(path),
                                 stdout=subprocess.DEVNULL,
                                 stderr=subprocess.DEVNULL)
                return True
            except:
                pass
        return False

    def open_settings(self):
        """Open the Settings window."""
        settings_window = tk.Toplevel(self.root)
        settings_window.title("Settings")
        settings_window.geometry("450x750")  # Increased height for new settings
        settings_window.attributes('-topmost', True)

        resolution_frame = tk.Frame(settings_window)
        resolution_frame.pack(pady=10)

        label = tk.Label(resolution_frame, text="Screen Resolution:", font=self.font_normal)
        label.pack()

        self.width_var = tk.StringVar(value=str(self.root.winfo_width()))
        self.height_var = tk.StringVar(value=str(self.root.winfo_height()))

        width_entry = tk.Entry(resolution_frame, textvariable=self.width_var, font=self.font_normal)
        width_entry.pack(pady=5)

        height_entry = tk.Entry(resolution_frame, textvariable=self.height_var, font=self.font_normal)
        height_entry.pack(pady=5)

        fullscreen_check = tk.Checkbutton(settings_window, text="Fullscreen Mode",
                                          variable=self.fullscreen_var, font=self.font_normal)
        fullscreen_check.pack(pady=5)

        reminder_check = tk.Checkbutton(settings_window, text="Show Friendly Reminders",
                                        variable=self.reminder_var, font=self.font_normal)
        reminder_check.pack(pady=5)

        apply_button = tk.Button(settings_window, text="Apply", font=self.font_button, command=self.apply_resolution)
        apply_button = tk.Button(settings_window, text="Apply", font=self.font_button, command=self.apply_resolution)
        apply_button.pack(pady=20)

        # Security Section
        security_frame = tk.LabelFrame(settings_window, text=" Security ", font=self.font_normal)
        security_frame.pack(pady=10, padx=20, fill=tk.X)

        self.pin_btn_text = tk.StringVar(value="Set PIN" if self.pin is None else "Change PIN")
        pin_button = tk.Button(security_frame, textvariable=self.pin_btn_text, font=self.font_button,
                               command=self.change_pin)
        pin_button.pack(pady=10)

        if self.pin:
            remove_pin_btn = tk.Button(security_frame, text="Remove PIN", font=self.font_button,
                                       command=self.remove_pin)
            remove_pin_btn.pack(pady=5)

        # Bouncing Image Section
        bounce_frame = tk.LabelFrame(settings_window, text=" Lock Screen Bouncing Image ", font=self.font_normal)
        bounce_frame.pack(pady=10, padx=20, fill=tk.X)

        tk.Checkbutton(bounce_frame, text="Enable Bouncing Image",
                       variable=self.bouncing_image_enabled_var, font=self.font_normal).pack(pady=5)

        tk.Button(bounce_frame, text="Pick Bouncing Image", font=self.font_button,
                  command=self.choose_bouncing_image).pack(pady=5)

        tk.Label(bounce_frame, text="Speed:", font=self.font_small).pack()
        self.speed_scale = tk.Scale(bounce_frame, from_=1, to=20, orient=tk.HORIZONTAL)
        self.speed_scale.set(self.bouncing_image_speed)
        self.speed_scale.pack(fill=tk.X, padx=20)

        tk.Label(bounce_frame, text="Size:", font=self.font_small).pack()
        self.size_scale = tk.Scale(bounce_frame, from_=50, to=400, orient=tk.HORIZONTAL)
        self.size_scale.set(self.bouncing_image_size)
        self.size_scale.pack(fill=tk.X, padx=20)

    def change_pin(self):
        """Open dialog to set or change PIN."""
        # Use custom input dialog
        new_pin = self.custom_input_dialog("Set PIN", "Enter new PIN:")
        if new_pin:
            self.pin = new_pin
            self.save_settings()
            messagebox.showinfo("Success", "PIN set successfully!")
            self.pin_btn_text.set("Change PIN")
            # Refresh settings window to show remove button if it wasn't there (simplified: just close and reopen or improved later)
            # For now simple update

    def remove_pin(self):
        """Remove the security PIN."""
        if messagebox.askyesno("Confirm", "Are you sure you want to remove the PIN?"):
            self.pin = None
            self.save_settings()
            messagebox.showinfo("Success", "PIN removed.")
            self.pin_btn_text.set("Set PIN")

    def choose_bouncing_image(self):
        """Pick an image for the bouncing lock screen feature."""
        path = filedialog.askopenfilename(title="Select Bouncing Image",
                                          filetypes=[("Image Files", "*.png;*.jpg;*.jpeg;*.bmp")])
        if path:
            self.bouncing_image_path = path
            messagebox.showinfo("Success", "Bouncing image selected!")

    def apply_resolution(self):
        """Apply the new screen resolution and settings."""
        # Update bouncing image settings from sliders
        if hasattr(self, 'speed_scale'):
            self.bouncing_image_speed = self.speed_scale.get()
        if hasattr(self, 'size_scale'):
            self.bouncing_image_size = self.size_scale.get()

        # Apply fullscreen mode
        if self.fullscreen_var.get():
            if not self.root.attributes('-fullscreen'):
                self.root.attributes('-fullscreen', True)
                messagebox.showinfo("Fullscreen Mode", "Fullscreen mode enabled. Press F11 or ESC to exit.")
        else:
            self.root.attributes('-fullscreen', False)
            width = self.width_var.get()
            height = self.height_var.get()

            try:
                width = int(width)
                height = int(height)
                self.root.geometry(f"{width}x{height}")
                self.root.resizable(False, False)
                messagebox.showinfo("Success", "Resolution applied successfully!")
                # Update background size
                self.desktop_frame.config(width=width, height=height)
                if self.background_image_path:
                    self.set_background_image(self.background_image_path)
            except ValueError:
                messagebox.showerror("Error", "Invalid resolution values.")

        self.save_settings()

    def toggle_fullscreen(self, event=None):
        """Toggle fullscreen mode with F11."""
        is_fullscreen = self.root.attributes('-fullscreen')
        self.root.attributes('-fullscreen', not is_fullscreen)
        # Update the fullscreen variable
        self.fullscreen_var.set(not is_fullscreen)
        self.save_settings()

    def exit_fullscreen(self, event=None):
        """Exit fullscreen mode when Esc is pressed."""
        if self.root.attributes('-fullscreen'):
            self.root.attributes('-fullscreen', False)
            self.fullscreen_var.set(False)
            self.save_settings()

    def open_customize(self):
        """Open the Customize window with font options."""
        customize_window = tk.Toplevel(self.root)
        customize_window.title("Customize Desktop")
        customize_window.geometry("400x450")  # Increased height for font customization
        customize_window.attributes('-topmost', True)

        # Current font display
        font_info_frame = tk.Frame(customize_window)
        font_info_frame.pack(pady=10, fill=tk.X, padx=20)

        tk.Label(font_info_frame, text="Current Font:", font=self.font_normal).pack(anchor="w")
        tk.Label(font_info_frame, text=self.custom_font_name, font=(self.font_family, 12, "bold"),
                 fg="blue").pack(anchor="w", pady=5)

        # Font customization section
        font_frame = tk.LabelFrame(customize_window, text=" Font Customization ", font=self.font_normal)
        font_frame.pack(pady=10, padx=20, fill=tk.X)

        tk.Label(font_frame, text="Enter font name:", font=self.font_small).pack(anchor="w", padx=10, pady=5)

        self.font_entry = tk.Entry(font_frame, font=self.font_normal)
        self.font_entry.pack(fill=tk.X, padx=10, pady=5)
        self.font_entry.insert(0, self.custom_font_name)

        # Font check button
        check_button = tk.Button(font_frame, text="Check Font Availability",
                                 font=self.font_button, command=self.check_font)
        check_button.pack(pady=10, padx=10)

        # Apply font button
        apply_font_button = tk.Button(font_frame, text="Apply Font",
                                      font=self.font_button, command=self.apply_custom_font)
        apply_font_button.pack(pady=5, padx=10)

        # Separator
        separator = tk.Frame(customize_window, height=2, bd=1, relief=tk.SUNKEN)
        separator.pack(fill=tk.X, padx=20, pady=10)

        # Background Color
        color_button = tk.Button(customize_window, text="Change Background Color",
                                 font=self.font_button, command=self.choose_background_color)
        color_button.pack(pady=5)

        # Background Image
        image_button = tk.Button(customize_window, text="Set Background Image",
                                 font=self.font_button, command=self.choose_background_image)
        image_button.pack(pady=5)

        # Remove Background Image
        remove_image_button = tk.Button(customize_window, text="Remove Background Image",
                                        font=self.font_button, command=self.remove_background_image)
        remove_image_button.pack(pady=5)

    def check_font(self):
        """Check if the entered font is available on the system."""
        font_name = self.font_entry.get().strip()
        if not font_name:
            messagebox.showwarning("No Font", "Please enter a font name.")
            return

        available_fonts = font.families()
        if font_name in available_fonts:
            # Create a custom dialog to show font preview
            self.show_font_preview(font_name, available=True)
        else:
            # Create a custom dialog for font not found
            self.show_font_preview(font_name, available=False)

    def show_font_preview(self, font_name, available=True):
        """Show a custom dialog with font information."""
        preview_window = tk.Toplevel(self.root)
        preview_window.title("Font Information")
        preview_window.geometry("500x300")
        preview_window.attributes('-topmost', True)

        # Center the window
        preview_window.update_idletasks()
        x = (preview_window.winfo_screenwidth() // 2) - (500 // 2)
        y = (preview_window.winfo_screenheight() // 2) - (300 // 2)
        preview_window.geometry(f"+{x}+{y}")

        if available:
            # Font is available
            tk.Label(preview_window, text="✓ Font Available!",
                     font=(self.font_family, 16, "bold"), fg="green").pack(pady=10)

            tk.Label(preview_window, text=f"Font Name: {font_name}",
                     font=self.font_normal).pack(pady=5)

            # Show font preview if it exists
            tk.Label(preview_window, text="Preview:",
                     font=self.font_normal).pack(pady=10)

            tk.Label(preview_window, text="The quick brown fox jumps over the lazy dog",
                     font=(font_name, 14)).pack(pady=10)

            tk.Label(preview_window, text="ABCDEFGHIJKLMNOPQRSTUVWXYZ\nabcdefghijklmnopqrstuvwxyz\n1234567890",
                     font=(font_name, 12)).pack(pady=10)

            tk.Label(preview_window, text="\nThis font is available on your system.\nClick 'Apply Font' to use it.",
                     font=self.font_small).pack(pady=10)
        else:
            # Font not found
            tk.Label(preview_window, text="⚠ Font Not Found",
                     font=(self.font_family, 16, "bold"), fg="red").pack(pady=10)

            tk.Label(preview_window, text=f"Font '{font_name}' is not available on your system.",
                     font=self.font_normal, wraplength=450).pack(pady=10)

            # Show similar fonts
            available_fonts = font.families()
            similar_fonts = [f for f in available_fonts if font_name.lower() in f.lower()]

            if similar_fonts:
                tk.Label(preview_window, text="\nSimilar fonts found:",
                         font=self.font_normal).pack(pady=5)

                # Create a scrollable frame for similar fonts
                frame = tk.Frame(preview_window)
                frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=5)

                canvas = tk.Canvas(frame, height=100)
                scrollbar = tk.Scrollbar(frame, orient="vertical", command=canvas.yview)
                scrollable_frame = tk.Frame(canvas)

                scrollable_frame.bind(
                    "<Configure>",
                    lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
                )

                canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
                canvas.configure(yscrollcommand=scrollbar.set)

                for similar_font in similar_fonts[:10]:  # Limit to 10 fonts
                    tk.Label(scrollable_frame, text=f"• {similar_font}",
                             font=self.font_small, anchor="w").pack(fill=tk.X)

                canvas.pack(side="left", fill=tk.BOTH, expand=True)
                scrollbar.pack(side="right", fill="y")

        # Close button
        tk.Button(preview_window, text="Close", font=self.font_button,
                  command=preview_window.destroy).pack(pady=20)

    def apply_custom_font(self):
        """Apply the custom font to the entire application."""
        font_name = self.font_entry.get().strip()
        if not font_name:
            messagebox.showwarning("No Font", "Please enter a font name.")
            return

        # Update the font name
        self.custom_font_name = font_name

        # Re-setup fonts with the new custom font
        self.setup_fonts()

        # Save settings
        self.save_settings()

        # Show custom restart dialog
        self.show_restart_dialog(font_name)

    def show_restart_dialog(self, font_name):
        """Show a custom dialog asking to restart the application."""
        restart_window = tk.Toplevel(self.root)
        restart_window.title("Font Applied")
        restart_window.geometry("500x250")
        restart_window.attributes('-topmost', True)

        # Center the window
        restart_window.update_idletasks()
        x = (restart_window.winfo_screenwidth() // 2) - (500 // 2)
        y = (restart_window.winfo_screenheight() // 2) - (250 // 2)
        restart_window.geometry(f"+{x}+{y}")

        tk.Label(restart_window, text="✓ Font Applied Successfully!",
                 font=(self.font_family, 16, "bold"), fg="green").pack(pady=20)

        tk.Label(restart_window, text=f"Font '{font_name}' has been saved to settings.",
                 font=self.font_normal, wraplength=450).pack(pady=10)

        tk.Label(restart_window,
                 text="To see the font change throughout the application,\nyou need to restart the program.",
                 font=self.font_normal, wraplength=450).pack(pady=10)

        tk.Label(restart_window, text="New windows will use the selected font.",
                 font=self.font_small, fg="blue").pack(pady=5)

        button_frame = tk.Frame(restart_window)
        button_frame.pack(pady=20)

        # Restart button
        restart_button = tk.Button(button_frame, text="Restart Now", font=self.font_button,
                                   command=lambda: self.restart_application(restart_window))
        restart_button.pack(side=tk.LEFT, padx=10)

        # Close button
        close_button = tk.Button(button_frame, text="Close", font=self.font_button,
                                 command=restart_window.destroy)
        close_button.pack(side=tk.LEFT, padx=10)

    def restart_application(self, window):
        """Restart the application."""
        window.destroy()

        # Save everything before restarting
        self.save_icons()
        self.save_settings()

        # Close current application
        self.root.destroy()

        # Restart the application
        python = sys.executable
        os.execl(python, python, *sys.argv)

    def choose_background_color(self):
        """Open color chooser to select background color."""
        color = colorchooser.askcolor(title="Choose Background Color")
        if color[1]:
            self.set_background_color(color[1])
            if self.background_label:
                self.background_label.destroy()
                self.background_label = None

    def choose_background_image(self):
        """Open file dialog to select a background image."""
        image_path = filedialog.askopenfilename(title="Select Background Image",
                                                filetypes=[("Image Files", "*.png;*.jpg;*.jpeg;*.bmp")])
        if image_path:
            self.set_background_image(image_path)

    def remove_background_image(self):
        """Remove the background image and revert to background color."""
        if self.background_label:
            self.background_label.destroy()
            self.background_label = None
        self.background_image_path = None
        self.desktop_frame.configure(bg=self.background_color)
        self.save_settings()

    def open_explorer(self):
        """Open the File Explorer window."""
        explorer_window = tk.Toplevel(self.root)
        explorer_window.title("File Explorer")
        explorer_window.geometry("600x400")
        explorer_window.attributes('-topmost', True)

        self.file_listbox = tk.Listbox(explorer_window, font=self.font_normal)
        self.file_listbox.pack(fill=tk.BOTH, expand=True)

        self.populate_file_list()

        explorer_toolbar = tk.Frame(explorer_window)
        explorer_toolbar.pack(side=tk.BOTTOM, fill=tk.X)

        back_button = tk.Button(explorer_toolbar, text="<", font=self.font_button, command=self.go_back)
        back_button.pack(side=tk.LEFT, padx=5, pady=5)

        enter_button = tk.Button(explorer_toolbar, text=">", font=self.font_button, command=self.enter_directory)
        enter_button.pack(side=tk.LEFT, padx=5, pady=5)

        new_file_button = tk.Button(explorer_toolbar, text="New File", font=self.font_button,
                                    command=self.create_new_file)
        new_file_button.pack(side=tk.LEFT, padx=5, pady=5)

        new_folder_button = tk.Button(explorer_toolbar, text="New Folder", font=self.font_button,
                                      command=self.create_new_folder)
        new_folder_button.pack(side=tk.LEFT, padx=5, pady=5)

        delete_button = tk.Button(explorer_toolbar, text="Delete", font=self.font_button, command=self.delete_selected)
        delete_button.pack(side=tk.LEFT, padx=5, pady=5)

    def populate_file_list(self):
        """Populate the file list in the File Explorer."""
        self.file_listbox.delete(0, tk.END)
        if os.path.exists(self.current_directory):
            for item in os.listdir(self.current_directory):
                self.file_listbox.insert(tk.END, item)

    def go_back(self):
        """Navigate back to the parent directory."""
        parent_directory = os.path.dirname(self.current_directory)
        if os.path.commonpath([self.working_directory]) in os.path.commonpath([parent_directory]):
            self.current_directory = parent_directory
            self.populate_file_list()

    def enter_directory(self):
        """Enter the selected directory."""
        selected = self.file_listbox.get(tk.ACTIVE)
        new_directory = os.path.join(self.current_directory, selected)
        if os.path.isdir(new_directory):
            self.current_directory = new_directory
            self.populate_file_list()

    def create_new_file(self):
        """Create a new file in the current directory."""
        # Use custom dialog for file name input
        filename = self.custom_input_dialog("New File", "Enter file name:")
        if filename:
            open(os.path.join(self.current_directory, filename), 'w').close()
            self.populate_file_list()

    def create_new_folder(self):
        """Create a new folder in the current directory."""
        # Use custom dialog for folder name input
        foldername = self.custom_input_dialog("New Folder", "Enter folder name:")
        if foldername:
            os.makedirs(os.path.join(self.current_directory, foldername), exist_ok=True)
            self.populate_file_list()

    def delete_selected(self):
        """Delete the selected file or folder."""
        selected = self.file_listbox.get(tk.ACTIVE)
        path = os.path.join(self.current_directory, selected)
        protected_paths = [
            os.path.join(self.working_directory, 'System'),
            os.path.join(self.working_directory, 'Home')
        ]
        if os.path.commonpath([path]) not in protected_paths:
            try:
                if os.path.isdir(path):
                    shutil.rmtree(path)
                else:
                    os.remove(path)
                self.populate_file_list()
            except Exception as e:
                messagebox.showerror("Delete Error", f"Failed to delete: {e}")
        else:
            messagebox.showwarning("Protected Folder", "You cannot delete this folder.")

    def open_terminal(self):
        """Open the Terminal window."""
        terminal_window = tk.Toplevel(self.root)
        terminal_window.title("Terminal")
        terminal_window.geometry("600x400")
        terminal_window.attributes('-topmost', True)

        terminal_label = tk.Label(terminal_window, text="Enter Python code and press Shift+F10 to run:",
                                  font=self.font_normal)
        terminal_label.pack(pady=5)

        self.terminal_entry = tk.Entry(terminal_window, font=self.font_normal)
        self.terminal_entry.pack(fill=tk.X, padx=5, pady=5)
        self.terminal_entry.focus()

        self.terminal_entry.bind("<Shift-F10>", self.run_command_in_new_window)

    def run_command_in_new_window(self, event):
        """Execute the command entered in the terminal."""
        command = self.terminal_entry.get()
        self.terminal_entry.delete(0, tk.END)

        # Create window for output
        output_window = tk.Toplevel(self.root)
        output_window.title("Command Output")
        output_window.geometry("500x300")
        output_text = tk.Text(output_window, font=self.font_normal)
        output_text.pack(fill=tk.BOTH, expand=True)

        # Create window for errors
        error_window = tk.Toplevel(self.root)
        error_window.title("Error Output")
        error_window.geometry("500x200")
        error_text = tk.Text(error_window, font=self.font_normal)
        error_text.pack(fill=tk.BOTH, expand=True)

        # Redirect stdout and stderr
        old_stdout = sys.stdout
        old_stderr = sys.stderr
        sys.stdout = io.StringIO()
        sys.stderr = io.StringIO()

        try:
            exec(command, {})
            output = sys.stdout.getvalue()
            error = sys.stderr.getvalue()

            if output.strip():
                output_text.insert(tk.END, output)
            else:
                output_text.insert(tk.END, "No Output.\n")

            if error.strip():
                error_text.insert(tk.END, error)
            else:
                error_text.insert(tk.END, "No Errors.\n")

        except Exception as e:
            error_text.insert(tk.END, f"Exception: {e}\n")
            output_text.insert(tk.END, "No Output.\n")

        finally:
            # Reset stdout and stderr
            sys.stdout = old_stdout
            sys.stderr = old_stderr

        output_text.see(tk.END)
        error_text.see(tk.END)

    def open_text_editor(self, file_path=None):
        """Open the Text Editor window."""
        editor_window = tk.Toplevel(self.root)
        editor_window.title("Text Editor")
        editor_window.geometry("600x400")
        editor_window.attributes('-topmost', True)

        self.editor_text = tk.Text(editor_window, font=self.font_normal)
        self.editor_text.pack(fill=tk.BOTH, expand=True)

        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    self.editor_text.insert(tk.END, content)
                editor_window.title(f"Text Editor - {os.path.basename(file_path)}")
                self.current_open_file = file_path
            except Exception as e:
                messagebox.showerror("File Error", f"Failed to open file: {e}")
                self.current_open_file = None
        else:
            self.current_open_file = None

        # Bind Ctrl+S to save function
        editor_window.bind('<Control-s>', self.save_text)

        # Reference to track the editor window
        self.editor_window = editor_window

    def save_text(self, event=None):
        """Save the content in the Text Editor."""
        if hasattr(self, 'editor_text'):
            content = self.editor_text.get("1.0", tk.END)
            if hasattr(self, 'current_open_file') and self.current_open_file:
                full_path = self.current_open_file
            else:
                # Use custom dialog for save path input
                save_path = self.custom_input_dialog(
                    "Save File",
                    "Enter save path including file name and extension (e.g., /Home/Document1.txt):"
                )
                if not save_path:
                    return
                full_path = os.path.join(self.working_directory, save_path.lstrip('/'))
                # Create directories if they don't exist
                os.makedirs(os.path.dirname(full_path), exist_ok=True)
                self.current_open_file = full_path

            try:
                with open(full_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                messagebox.showinfo("Save Successful", f"File saved to {full_path}")
            except Exception as e:
                messagebox.showerror("Save Error", f"Failed to save file: {e}")

    def update_clock(self):
        """Update the clock label every second."""
        now = datetime.now()
        current_time = now.strftime("%H:%M:%S | %Y-%m-%d")
        
        # Update all registered clock labels
        for label in self.clock_labels:
            try:
                if label.winfo_exists():
                    label.config(text=current_time)
            except:
                pass
                
        self.root.after(1000, self.update_clock)

    def update_battery(self):
        """Update the battery indicator."""
        try:
            battery = psutil.sensors_battery()

            if battery is None:
                # No battery detected
                self.battery_frame.pack_forget()
                # Also hide lock screen battery if exists (handled via setting text to empty or hiding frame in loop?)
                # For now just handle the main desktop one primarily for visibility
            else:
                # Battery detected, ensure frame is visible
                if not self.battery_frame.winfo_viewable():
                     # self.clock_label might be a problem if it's not the reliable anchor
                     # but sticking to pack(side=RIGHT) usually works.
                    self.battery_frame.pack(side=tk.RIGHT, padx=5, pady=5, after=self.clock_label)

                percent = battery.percent
                plugged = battery.power_plugged

                # Update all text labels
                for label in self.battery_labels:
                    try:
                        if label.winfo_exists():
                            label.config(text=f"{int(percent)}%")
                    except:
                        pass

                # Update all canvases
                for (canvas, w, h) in self.battery_canvases:
                    try:
                        if canvas.winfo_exists():
                            self.draw_battery_icon_on_canvas(canvas, w, h, percent, plugged)
                    except:
                        pass

        except Exception as e:
            # print(f"Error updating battery: {e}")
            self.battery_frame.pack_forget()

        # Update every 5 seconds
        self.root.after(5000, self.update_battery)

    def draw_battery_icon_on_canvas(self, canvas, w, h, percent, plugged):
        """Draw a battery icon on the specified canvas."""
        canvas.delete("all")

        # Dimensions
        padding = 2
        body_w = w - 6
        body_h = h - 2 * padding

        # Colors
        if percent > 50:
            color = "#4CAF50"  # Green
        elif percent > 20:
            color = "#FFC107"  # Amber
        else:
            color = "#F44336"  # Red

        if plugged:
            color = "#2196F3"  # Blue for charging

        # Draw Body Outline
        canvas.create_rectangle(
            2, padding,
            2 + body_w, padding + body_h,
            outline="white", width=2
        )

        # Draw Positive Terminal (Nubble)
        canvas.create_rectangle(
            2 + body_w, padding + body_h // 3,
            2 + body_w + 3, padding + 2 * body_h // 3,
            fill="white", outline=""
        )

        # Draw Fill
        fill_width = (body_w - 4) * (percent / 100)
        canvas.create_rectangle(
            4, padding + 2,
               4 + fill_width, padding + body_h - 2,
            fill=color, outline=""
        )

        # Draw user-friendly lightning bolt if plugged (optional overlay)
        if plugged:
            canvas.create_text(w / 2, h / 2, text="⚡", fill="white", font=("Arial", 10, "bold"))

    def show_power_menu(self):
        """Show the power menu options."""
        power_menu = tk.Menu(self.root, tearoff=0, font=self.font_menu)

        if self.pin:
        # Check if lock screen is already active
            is_locked = hasattr(self, 'lock_screen_frame') and self.lock_screen_frame.winfo_exists()
            if not is_locked:
                power_menu.add_command(label="Lock Screen", command=self.show_lock_screen)

        power_menu.add_command(label="Shutdown", command=self.on_closing)

        # Position near the power button
        x = self.root.winfo_width() - 100
        y = self.root.winfo_height() - 80
        power_menu.post(self.root.winfo_rootx() + x, self.root.winfo_rooty() + y)

    def show_lock_screen(self):
        """Display the lock screen."""
        self.lock_screen_frame = tk.Frame(self.root, width=self.screen_width, height=self.screen_height)
        self.lock_screen_frame.place(x=0, y=0, relwidth=1, relheight=1)

        # Background
        if self.background_image_path and os.path.exists(self.background_image_path):
            try:
                image = Image.open(self.background_image_path)
                image = image.resize((self.screen_width, self.screen_height), Image.LANCZOS)
                self.lock_bg_image = ImageTk.PhotoImage(image)
                bg_label = tk.Label(self.lock_screen_frame, image=self.lock_bg_image)
                bg_label.place(x=0, y=0, relwidth=1, relheight=1)
            except:
                self.lock_screen_frame.configure(bg=self.background_color)
        else:
            self.lock_screen_frame.configure(bg=self.background_color)

        # Lock Screen Toolbar
        lock_toolbar = tk.Frame(self.lock_screen_frame, bg="gray8", height=40)
        lock_toolbar.pack(side=tk.BOTTOM, fill=tk.X)

        # Power Button
        lock_power_btn = tk.Button(lock_toolbar, text="Power", font=self.font_button, command=self.show_power_menu,
                                      bg="red", fg="white")
        lock_power_btn.pack(side=tk.RIGHT, padx=5, pady=5)

        # Lock Screen Clock
        # Note: User requested Time AND Date. update_clock includes both.
        self.lock_clock_label = tk.Label(lock_toolbar, text="", font=self.font_normal, bg="gray8", fg="white")
        self.lock_clock_label.pack(side=tk.RIGHT, padx=10, pady=5)
        self.clock_labels.append(self.lock_clock_label)

        # Lock Screen Battery
        self.lock_battery_frame = tk.Frame(lock_toolbar, bg="gray8")
        self.lock_battery_frame.pack(side=tk.RIGHT, padx=5, pady=5)
        
        lock_bat_canvas = tk.Canvas(self.lock_battery_frame, width=40, height=20, bg="gray8", highlightthickness=0)
        lock_bat_canvas.pack(side=tk.LEFT)
        self.battery_canvases.append((lock_bat_canvas, 40, 20))
        
        lock_bat_label = tk.Label(self.lock_battery_frame, text="", font=self.font_small, bg="gray8", fg="white")
        lock_bat_label.pack(side=tk.LEFT, padx=(2, 0))
        self.battery_labels.append(lock_bat_label)

        # Unlock Button (Initial State)
        self.unlock_btn = tk.Button(self.lock_screen_frame, text="Unlock", font=self.font_title,
                                    command=self.show_pin_keypad)
        self.unlock_btn.place(relx=0.5, rely=0.5, anchor=tk.CENTER) # Centered again

        # Start bouncing image if enabled
        if self.bouncing_image_enabled_var.get():
            self.start_bouncing_image()

    def start_bouncing_image(self):
        """Initialize the bouncing image on the lock screen."""
        if not self.bouncing_image_path or not os.path.exists(self.bouncing_image_path):
            return

        try:
            img = Image.open(self.bouncing_image_path)
            img = img.resize((self.bouncing_image_size, self.bouncing_image_size), Image.LANCZOS)
            self.bounce_photo = ImageTk.PhotoImage(img)
            
            # Using a Label with black background or match lock screen? 
            # To stand out let's just make it a Label.
            self.bouncing_image_label = tk.Label(self.lock_screen_frame, image=self.bounce_photo, borderwidth=0)
            
            # Initial position
            try:
                # Use actual screen/window dimensions
                win_w = self.root.winfo_width()
                win_h = self.root.winfo_height()
                if win_w < 100: win_w = self.screen_width # Fallback for startup
                if win_h < 100: win_h = self.screen_height
                
                self.bounce_x = random.randint(0, max(1, win_w - self.bouncing_image_size))
                self.bounce_y = random.randint(0, max(1, win_h - self.bouncing_image_size))
                
                # Initial velocity
                self.bounce_dx = self.bouncing_image_speed
                self.bounce_dy = self.bouncing_image_speed
                
                # Randomize initial directions
                if random.random() > 0.5: self.bounce_dx *= -1
                if random.random() > 0.5: self.bounce_dy *= -1
                
                self.bouncing_image_label.place(x=self.bounce_x, y=self.bounce_y)
                self.update_bouncing_image()
            except Exception as e:
                print(f"Error in positioning bouncing image: {e}")
            
        except Exception as e:
            print(f"Error starting bouncing image: {e}")

    def update_bouncing_image(self):
        """Animation loop for the bouncing image."""
        if not hasattr(self, 'lock_screen_frame') or not self.lock_screen_frame.winfo_exists():
            return
            
        if not self.bouncing_image_enabled_var.get():
            return

        # Move
        self.bounce_x += self.bounce_dx
        self.bounce_y += self.bounce_dy

        # Use root dimensions to ensure it works in any resolution
        win_w = self.root.winfo_width()
        win_h = self.root.winfo_height()
        if win_w < 100: win_w = self.screen_width 
        if win_h < 100: win_h = self.screen_height

        # Bounce off edges
        if self.bounce_x <= 0 or self.bounce_x + self.bouncing_image_size >= win_w:
            self.bounce_dx = -self.bounce_dx
            self.bounce_x = max(0, min(self.bounce_x, win_w - self.bouncing_image_size))
            
        if self.bounce_y <= 0 or self.bounce_y + self.bouncing_image_size >= win_h:
            self.bounce_dy = -self.bounce_dy
            self.bounce_y = max(0, min(self.bounce_y, win_h - self.bouncing_image_size))

        self.bouncing_image_label.place(x=self.bounce_x, y=self.bounce_y)
        
        # Schedule next frame
        self.root.after(20, self.update_bouncing_image)

    def show_pin_keypad(self):
        """Show the PIN keypad on the lock screen."""
        self.unlock_btn.destroy()

        # Dark overlay - dynamic size based on content
        self.pin_overlay = tk.Frame(self.lock_screen_frame, bg="black")
        self.pin_overlay.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        
        # Header for Back Button
        header_frame = tk.Frame(self.pin_overlay, bg="black")
        header_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Back Button
        back_btn = tk.Button(header_frame, text="← Back", font=self.font_button, 
                             bg="black", fg="white", borderwidth=0,
                             command=self.back_to_lock_screen)
        back_btn.pack(side=tk.LEFT)

        tk.Label(self.pin_overlay, text="Enter PIN", font=self.font_title, fg="white", bg="black").pack(pady=(10, 20))

        self.pin_entry = tk.Entry(self.pin_overlay, font=self.font_title, show="*", justify='center')
        self.pin_entry.pack(pady=10, padx=40)

        keypad_frame = tk.Frame(self.pin_overlay, bg="black")
        keypad_frame.pack(pady=20, padx=20)

        buttons = [
            ('1', 0, 0), ('2', 0, 1), ('3', 0, 2),
            ('4', 1, 0), ('5', 1, 1), ('6', 1, 2),
            ('7', 2, 0), ('8', 2, 1), ('9', 2, 2),
            ('C', 3, 0), ('0', 3, 1), ('➜', 3, 2)
        ]

        for (text, row, col) in buttons:
            cmd = lambda t=text: self.keypad_press(t)
            btn = tk.Button(keypad_frame, text=text, font=self.font_title, width=4, height=2, command=cmd)
            btn.grid(row=row, column=col, padx=5, pady=5)

    def keypad_press(self, value):
        """Handle keypad button presses."""
        if value == 'C':
            self.pin_entry.delete(0, tk.END)
        elif value == '➜':
            self.verify_pin()
        else:
            self.pin_entry.insert(tk.END, value)

    def verify_pin(self):
        """Verify the entered PIN."""
        entered_pin = self.pin_entry.get()
        if entered_pin == self.pin:
            self.lock_screen_frame.destroy()
            # Clean up shared labels
            if hasattr(self, 'lock_clock_label') and self.lock_clock_label in self.clock_labels:
                self.clock_labels.remove(self.lock_clock_label)
            # Battery clean up - implicit via weak refs logic or updates check winfo_exists
            
        else:
            messagebox.showerror("Access Denied", "Incorrect PIN")
            self.pin_entry.delete(0, tk.END)

    def back_to_lock_screen(self):
        """Go back from PIN pad to the main lock screen view."""
        self.pin_overlay.destroy()
        
        # Re-create Unlock button
        self.unlock_btn = tk.Button(self.lock_screen_frame, text="Unlock", font=self.font_title,
                                    command=self.show_pin_keypad)
        self.unlock_btn.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

    def on_closing(self):
        """Handle the closing of the main window."""
        self.save_icons()
        self.save_settings()
        self.root.destroy()


def main():
    root = tk.Tk()
    app = DesktopApp(root)
    # Handle the closing event to save icons and settings
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()


if __name__ == "__main__":
    main()