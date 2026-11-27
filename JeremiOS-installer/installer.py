import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import os
import shutil
import sys
import winshell
from win32com.client import Dispatch
import json


class JeremiOSInstaller:
    def __init__(self, root):
        self.root = root
        self.root.title("JeremiOS Installer")
        self.root.geometry("600x500")
        self.root.resizable(False, False)

        # Set installer variables
        self.install_dir = os.path.join(os.path.expanduser("~"), "Documents", "JeremiOS")
        self.create_start_menu_shortcut = tk.BooleanVar(value=True)
        self.create_desktop_shortcut = tk.BooleanVar(value=True)
        self.install_wallpapers = tk.BooleanVar(value=True)
        self.install_apps = tk.BooleanVar(value=True)

        # Get the directory where the installer is located
        if getattr(sys, 'frozen', False):
            self.installer_dir = os.path.dirname(sys.executable)
        else:
            self.installer_dir = os.path.dirname(os.path.abspath(__file__))

        self.installer_data_dir = os.path.join(self.installer_dir, "installerdata")
        if not os.path.exists(os.path.join(self.installer_data_dir, "launcher.vbs")):
            repo_jeremios_dir = os.path.abspath(os.path.join(self.installer_dir, "..", "JeremiOS"))
            if os.path.exists(os.path.join(repo_jeremios_dir, "launcher.vbs")):
                self.installer_data_dir = repo_jeremios_dir

        self.setup_ui()

    def setup_ui(self):
        # Main frame
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Title
        title_label = ttk.Label(main_frame, text="JeremiOS Installer", font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 20))

        # Step 1: Installation Directory
        step1_frame = ttk.LabelFrame(main_frame, text="Step 1: Installation Directory", padding="10")
        step1_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))

        ttk.Label(step1_frame, text="Install JeremiOS to:").grid(row=0, column=0, sticky=tk.W)

        dir_frame = ttk.Frame(step1_frame)
        dir_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(5, 0))

        self.dir_entry = ttk.Entry(dir_frame, width=50)
        self.dir_entry.insert(0, self.install_dir)
        self.dir_entry.grid(row=0, column=0, sticky=(tk.W, tk.E))

        ttk.Button(dir_frame, text="Browse", command=self.browse_directory).grid(row=0, column=1, padx=(5, 0))

        dir_frame.columnconfigure(0, weight=1)

        # Step 2: Shortcuts
        step2_frame = ttk.LabelFrame(main_frame, text="Step 2: Create Shortcuts", padding="10")
        step2_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))

        ttk.Checkbutton(step2_frame, text="Create Start Menu shortcut",
                        variable=self.create_start_menu_shortcut).grid(row=0, column=0, sticky=tk.W)
        ttk.Checkbutton(step2_frame, text="Create Desktop shortcut",
                        variable=self.create_desktop_shortcut).grid(row=1, column=0, sticky=tk.W)

        # Step 3: Additional Components
        step3_frame = ttk.LabelFrame(main_frame, text="Step 3: Additional Components", padding="10")
        step3_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 20))

        ttk.Checkbutton(step3_frame, text="Install Extra Wallpapers",
                        variable=self.install_wallpapers).grid(row=0, column=0, sticky=tk.W)
        ttk.Checkbutton(step3_frame, text="Install Additional Apps",
                        variable=self.install_apps).grid(row=1, column=0, sticky=tk.W)

        # Progress bar
        self.progress = ttk.Progressbar(main_frame, orient=tk.HORIZONTAL, length=560, mode='determinate')
        self.progress.grid(row=4, column=0, columnspan=2, pady=(0, 10))

        # Status label
        self.status_label = ttk.Label(main_frame, text="Ready to install...")
        self.status_label.grid(row=5, column=0, columnspan=2, pady=(0, 10))

        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=6, column=0, columnspan=2)

        ttk.Button(button_frame, text="Install", command=self.start_installation).grid(row=0, column=0, padx=(0, 10))
        ttk.Button(button_frame, text="Cancel", command=self.root.quit).grid(row=0, column=1)

        main_frame.columnconfigure(0, weight=1)

    def browse_directory(self):
        directory = filedialog.askdirectory(initialdir=self.install_dir)
        if directory:
            self.install_dir = directory
            self.dir_entry.delete(0, tk.END)
            self.dir_entry.insert(0, directory)

    def update_status(self, message, progress=None):
        self.status_label.config(text=message)
        if progress is not None:
            self.progress['value'] = progress
        self.root.update_idletasks()

    def copy_directory(self, src, dst):
        """Copy directory recursively with better error handling"""
        try:
            print(f"Copying directory: {src} -> {dst}")  # Debug
            if os.path.exists(dst):
                shutil.rmtree(dst)
            shutil.copytree(src, dst)
            print(f"Successfully copied: {src} -> {dst}")  # Debug
            return True
        except Exception as e:
            print(f"Error copying directory {src} to {dst}: {e}")  # Debug
            return False

    def create_shortcut(self, target, shortcut_path, description):
        """Create Windows shortcut for VBS launcher"""
        try:
            shell = Dispatch('WScript.Shell')
            shortcut = shell.CreateShortCut(shortcut_path)
            shortcut.Targetpath = "wscript.exe"  # Use wscript.exe to run VBS files
            shortcut.Arguments = f'"{target}"'  # Pass the VBS file as argument
            shortcut.WorkingDirectory = os.path.dirname(target)
            shortcut.Description = description

            # Set icon if available
            icon_path = os.path.join(os.path.dirname(target), "icon.ico")
            if os.path.exists(icon_path):
                shortcut.IconLocation = icon_path

            shortcut.save()
            return True
        except Exception as e:
            print(f"Error creating shortcut: {e}")
            return False

    def start_installation(self):
        # Validate installation directory
        self.install_dir = self.dir_entry.get().strip()
        if not self.install_dir:
            messagebox.showerror("Error", "Please select an installation directory")
            return

        # Confirm installation
        result = messagebox.askyesno("Confirm Installation",
                                     f"JeremiOS will be installed to:\n{self.install_dir}\n\nProceed with installation?")
        if not result:
            return

        # Start installation process
        try:
            self.perform_installation()
        except Exception as e:
            messagebox.showerror("Installation Error", f"An error occurred during installation:\n{str(e)}")

    def perform_installation(self):
        total_steps = 4
        current_step = 0

        # Step 1: Create installation directory
        current_step += 1
        self.update_status("Creating installation directory...", (current_step / total_steps) * 100)

        os.makedirs(self.install_dir, exist_ok=True)

        # Step 2: Copy launcher files
        current_step += 1
        self.update_status("Copying application files...", (current_step / total_steps) * 100)

        # Check for required files
        source_vbs = os.path.join(self.installer_data_dir, "launcher.vbs")
        source_py = os.path.join(self.installer_data_dir, "W10JeremiOS.py")
        source_ico = os.path.join(self.installer_data_dir, "icon.ico")

        # Check if launcher.vbs exists
        if not os.path.exists(source_vbs):
            messagebox.showerror("Error",
                                 "launcher.vbs not found in installerdata folder. Installation cannot continue.")
            return

        # Copy launcher.vbs
        target_vbs = os.path.join(self.install_dir, "launcher.vbs")
        shutil.copy2(source_vbs, target_vbs)

        # Copy W10JeremiOS.py if it exists
        if os.path.exists(source_py):
            target_py = os.path.join(self.install_dir, "W10JeremiOS.py")
            shutil.copy2(source_py, target_py)
        else:
            print("W10JeremiOS.py not found in installerdata folder.")

        # Copy icon.ico if it exists
        if os.path.exists(source_ico):
            target_ico = os.path.join(self.install_dir, "icon.ico")
            shutil.copy2(source_ico, target_ico)
        else:
            print("icon.ico not found in installerdata folder.")

        # Step 3: Copy additional components
        current_step += 1
        self.update_status("Installing additional components...", (current_step / total_steps) * 100)

        my_python_os_dir = os.path.join(self.install_dir, "MyPythonOS")

        # Create MyPythonOS directory structure
        os.makedirs(os.path.join(my_python_os_dir, "Home"), exist_ok=True)
        os.makedirs(os.path.join(my_python_os_dir, "System"), exist_ok=True)

        # Copy wallpapers if selected
        if self.install_wallpapers.get():
            wallpapers_src = os.path.join(self.installer_data_dir, "images")
            wallpapers_dst = os.path.join(my_python_os_dir, "System", "images")

            print(f"Looking for wallpapers at: {wallpapers_src}")
            print(f"Wallpapers exist: {os.path.exists(wallpapers_src)}")

            if os.path.exists(wallpapers_src):
                try:
                    self.copy_directory(wallpapers_src, wallpapers_dst)
                    print(f"Wallpapers copied to: {wallpapers_dst}")
                except Exception as e:
                    print(f"Error copying wallpapers: {e}")
            else:
                print("Wallpapers source directory not found!")

        # Copy apps if selected
        if self.install_apps.get():
            apps_src = os.path.join(self.installer_data_dir, "apps")
            apps_dst = os.path.join(my_python_os_dir, "Home", "apps")

            print(f"Looking for apps at: {apps_src}")
            print(f"Apps exist: {os.path.exists(apps_src)}")

            if os.path.exists(apps_src):
                try:
                    self.copy_directory(apps_src, apps_dst)
                    print(f"Apps copied to: {apps_dst}")
                except Exception as e:
                    print(f"Error copying apps: {e}")
            else:
                print("Apps source directory not found!")

        # Copy MyPythonOS content if exists
        my_python_os_src = os.path.join(self.installer_data_dir, "MyPythonOS")
        print(f"Looking for MyPythonOS at: {my_python_os_src}")
        print(f"MyPythonOS exists: {os.path.exists(my_python_os_src)}")

        if os.path.exists(my_python_os_src):
            try:
                # Copy the entire MyPythonOS directory structure
                for root, dirs, files in os.walk(my_python_os_src):
                    for file in files:
                        src_file = os.path.join(root, file)
                        # Calculate relative path to maintain directory structure
                        rel_path = os.path.relpath(src_file, my_python_os_src)
                        dst_file = os.path.join(my_python_os_dir, rel_path)

                        # Create destination directory if it doesn't exist
                        os.makedirs(os.path.dirname(dst_file), exist_ok=True)
                        shutil.copy2(src_file, dst_file)
                        print(f"Copied: {src_file} -> {dst_file}")
            except Exception as e:
                print(f"Error copying MyPythonOS: {e}")

        # Step 4: Create shortcuts
        current_step += 1
        self.update_status("Creating shortcuts...", (current_step / total_steps) * 100)

        # Target is now the launcher.vbs file
        target_launcher = os.path.join(self.install_dir, "launcher.vbs")

        if self.create_start_menu_shortcut:
            try:
                start_menu_dir = os.path.join(winshell.start_menu(), "Programs", "JeremiOS")
                os.makedirs(start_menu_dir, exist_ok=True)
                shortcut_path = os.path.join(start_menu_dir, "JeremiOS.lnk")
                success = self.create_shortcut(target_launcher, shortcut_path, "JeremiOS")

                if success:
                    print("Start Menu shortcut created successfully")
                else:
                    print("Failed to create Start Menu shortcut")
            except Exception as e:
                print(f"Failed to create Start Menu shortcut: {e}")

        if self.create_desktop_shortcut:
            try:
                desktop = winshell.desktop()
                shortcut_path = os.path.join(desktop, "JeremiOS.lnk")
                success = self.create_shortcut(target_launcher, shortcut_path, "JeremiOS")

                if success:
                    print("Desktop shortcut created successfully")
                else:
                    print("Failed to create Desktop shortcut")
            except Exception as e:
                print(f"Failed to create Desktop shortcut: {e}")

        # Final step
        self.update_status("Installation complete!", 100)

        # Save installation settings
        settings = {
            'install_dir': self.install_dir,
            'start_menu_shortcut': self.create_start_menu_shortcut.get(),
            'desktop_shortcut': self.create_desktop_shortcut.get(),
            'wallpapers_installed': self.install_wallpapers.get(),
            'apps_installed': self.install_apps.get(),
            'launcher_installed': True,
            'python_script_installed': os.path.exists(source_py),
            'icon_installed': os.path.exists(source_ico)
        }

        settings_file = os.path.join(self.install_dir, "install_settings.json")
        with open(settings_file, 'w') as f:
            json.dump(settings, f, indent=4)

        # Show completion message
        completion_message = f"""Installation completed!

Installation directory: {self.install_dir}

✓ Launcher.vbs installed
{"✓ Python script installed" if os.path.exists(source_py) else "✗ Python script NOT found in installerdata"}
{"✓ Icon installed" if os.path.exists(source_ico) else "✗ Icon NOT found in installerdata"}

Shortcuts will launch JeremiOS via launcher.vbs.

You can now run JeremiOS from the shortcuts or by double-clicking launcher.vbs."""

        messagebox.showinfo("Installation Complete", completion_message)


def main():
    root = tk.Tk()
    app = JeremiOSInstaller(root)
    root.mainloop()


if __name__ == "__main__":
    main()