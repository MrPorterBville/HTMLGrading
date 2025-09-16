import os
import time
import zipfile
import webbrowser
import sys
import threading
import queue
import re
from pathlib import Path
from collections import Counter
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

# --- Third-party library for HTML parsing ---
# Make sure to install it with: pip install beautifulsoup4
try:
    from bs4 import BeautifulSoup
except ImportError:
    print("BeautifulSoup library not found.")
    print("Please install it by running: pip install beautifulsoup4")
    sys.exit(1)


# --- GUI Imports ---
import tkinter as tk
from tkinter import filedialog, scrolledtext, messagebox


# --- Color Contrast Calculation Helpers ---

def parse_color_to_rgb(color_string):
    """Converts a CSS color string to an (r, g, b) tuple."""
    color_string = color_string.lower().strip()
    
    # Expanded dictionary of CSS color names
    color_names = {
        'aliceblue': '#f0f8ff', 'antiquewhite': '#faebd7', 'aqua': '#00ffff',
        'aquamarine': '#7fffd4', 'azure': '#f0ffff', 'beige': '#f5f5dc',
        'bisque': '#ffe4c4', 'black': '#000000', 'blanchedalmond': '#ffebcd',
        'blue': '#0000ff', 'blueviolet': '#8a2be2', 'brown': '#a52a2a',
        'burlywood': '#deb887', 'cadetblue': '#5f9ea0', 'chartreuse': '#7fff00',
        'chocolate': '#d2691e', 'coral': '#ff7f50', 'cornflowerblue': '#6495ed',
        'cornsilk': '#fff8dc', 'crimson': '#dc143c', 'cyan': '#00ffff',
        'darkblue': '#00008b', 'darkcyan': '#008b8b', 'darkgoldenrod': '#b8860b',
        'darkgray': '#a9a9a9', 'darkgreen': '#006400', 'darkkhaki': '#bdb76b',
        'darkmagenta': '#8b008b', 'darkolivegreen': '#556b2f', 'darkorange': '#ff8c00',
        'darkorchid': '#9932cc', 'darkred': '#8b0000', 'darksalmon': '#e9967a',
        'darkseagreen': '#8fbc8f', 'darkslateblue': '#483d8b', 'darkslategray': '#2f4f4f',
        'darkturquoise': '#00ced1', 'darkviolet': '#9400d3', 'deeppink': '#ff1493',
        'deepskyblue': '#00bfff', 'dimgray': '#696969', 'dodgerblue': '#1e90ff',
        'firebrick': '#b22222', 'floralwhite': '#fffaf0', 'forestgreen': '#228b22',
        'fuchsia': '#ff00ff', 'gainsboro': '#dcdcdc', 'ghostwhite': '#f8f8ff',
        'gold': '#ffd700', 'goldenrod': '#daa520', 'gray': '#808080',
        'green': '#008000', 'greenyellow': '#adff2f', 'honeydew': '#f0fff0',
        'hotpink': '#ff69b4', 'indianred': '#cd5c5c', 'indigo': '#4b0082',
        'ivory': '#fffff0', 'khaki': '#f0e68c', 'lavender': '#e6e6fa',
        'lavenderblush': '#fff0f5', 'lawngreen': '#7cfc00', 'lemonchiffon': '#fffacd',
        'lightblue': '#add8e6', 'lightcoral': '#f08080', 'lightcyan': '#e0ffff',
        'lightgoldenrodyellow': '#fafad2', 'lightgray': '#d3d3d3', 'lightgreen': '#90ee90',
        'lightpink': '#ffb6c1', 'lightsalmon': '#ffa07a', 'lightseagreen': '#20b2aa',
        'lightskyblue': '#87cefa', 'lightslategray': '#778899', 'lightsteelblue': '#b0c4de',
        'lightyellow': '#ffffe0', 'lime': '#00ff00', 'limegreen': '#32cd32',
        'linen': '#faf0e6', 'magenta': '#ff00ff', 'maroon': '#800000',
        'mediumaquamarine': '#66cdaa', 'mediumblue': '#0000cd', 'mediumorchid': '#ba55d3',
        'mediumpurple': '#9370db', 'mediumseagreen': '#3cb371', 'mediumslateblue': '#7b68ee',
        'mediumspringgreen': '#00fa9a', 'mediumturquoise': '#48d1cc', 'mediumvioletred': '#c71585',
        'midnightblue': '#191970', 'mintcream': '#f5fffa', 'mistyrose': '#ffe4e1',
        'moccasin': '#ffe4b5', 'navajowhite': '#ffdead', 'navy': '#000080',
        'oldlace': '#fdf5e6', 'olive': '#808080', 'olivedrab': '#6b8e23',
        'orange': '#ffa500', 'orangered': '#ff4500', 'orchid': '#da70d6',
        'palegoldenrod': '#eee8aa', 'palegreen': '#98fb98', 'paleturquoise': '#afeeee',
        'palevioletred': '#db7093', 'papayawhip': '#ffefd5', 'peachpuff': '#ffdab9',
        'peru': '#cd853f', 'pink': '#ffc0cb', 'plum': '#dda0dd',
        'powderblue': '#b0e0e6', 'purple': '#800080', 'rebeccapurple': '#663399',
        'red': '#ff0000', 'rosybrown': '#bc8f8f', 'royalblue': '#4169e1',
        'saddlebrown': '#8b4513', 'salmon': '#fa8072', 'sandybrown': '#f4a460',
        'seagreen': '#2e8b57', 'seashell': '#fff5ee', 'sienna': '#a0522d',
        'silver': '#c0c0c0', 'skyblue': '#87ceeb', 'slateblue': '#6a5acd',
        'slategray': '#708090', 'snow': '#fffafa', 'springgreen': '#00ff7f',
        'steelblue': '#4682b4', 'tan': '#d2b48c', 'teal': '#008080',
        'thistle': '#d8bfd8', 'tomato': '#ff6347', 'turquoise': '#40e0d0',
        'violet': '#ee82ee', 'wheat': '#f5deb3', 'white': '#ffffff',
        'whitesmoke': '#f5f5f5', 'yellow': '#ffff00', 'yellowgreen': '#9acd32'
    }

    if color_string in color_names:
        color_string = color_names[color_string]

    # Hex color (#RRGGBB or #RGB)
    if color_string.startswith('#'):
        hex_val = color_string[1:]
        if len(hex_val) == 3:
            hex_val = "".join([c * 2 for c in hex_val])
        if len(hex_val) == 6:
            return tuple(int(hex_val[i:i+2], 16) for i in (0, 2, 4))

    # RGB color (rgb(r, g, b))
    if color_string.startswith('rgb'):
        match = re.search(r'rgb\((\d+),\s*(\d+),\s*(\d+)\)', color_string)
        if match:
            return tuple(int(c) for c in match.groups())
            
    return None # Return None if format is not recognized

def get_luminance(r, g, b):
    """Calculates the relative luminance of an RGB color."""
    srgb = [x / 255.0 for x in (r, g, b)]
    linear_rgb = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb]
    return 0.2126 * linear_rgb[0] + 0.7152 * linear_rgb[1] + 0.0722 * linear_rgb[2]

def calculate_contrast_ratio(rgb1, rgb2):
    """Calculates the contrast ratio between two RGB colors."""
    lum1 = get_luminance(*rgb1)
    lum2 = get_luminance(*rgb2)
    
    if lum1 > lum2:
        return (lum1 + 0.05) / (lum2 + 0.05)
    else:
        return (lum2 + 0.05) / (lum1 + 0.05)

def get_style_property(element, prop):
    """Extracts a specific CSS property from an element's style attribute."""
    if element.has_attr('style'):
        styles = element['style'].split(';')
        for style in styles:
            if ':' in style:
                key, value = style.split(':', 1)
                if key.strip().lower() == prop:
                    return value.strip()
    return None

def get_effective_background_color(element):
    """Traverses up the DOM to find the effective background color."""
    if not element:
        return 'white' # Base case: default background
        
    bg_color = get_style_property(element, 'background-color')
    if bg_color:
        return bg_color
        
    return get_effective_background_color(element.parent)


def generate_html_analysis_report(file_path):
    """
    Analyzes an HTML file and generates a formatted report.
    Uses BeautifulSoup to parse the HTML.
    """
    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            soup = BeautifulSoup(f, 'html.parser')

        # --- Basic Info ---
        title = soup.title.string if soup.title else "No <title> tag found"

        # --- Tag Count ---
        all_tags = [tag.name for tag in soup.find_all(True)]
        tag_counts = Counter(all_tags)
        tag_report = "\n".join([f"  - <{tag}>: {count}" for tag, count in sorted(tag_counts.items())])

        # --- Unique Inline Style Properties ---
        styled_elements = soup.find_all(style=True)
        unique_style_properties = set()
        for el in styled_elements:
            declarations = el['style'].split(';')
            for decl in declarations:
                if ':' in decl:
                    prop = decl.split(':')[0].strip()
                    if prop: unique_style_properties.add(prop)
        style_report = "\n".join([f"  - {prop}" for prop in sorted(list(unique_style_properties))]) if unique_style_properties else "  - None found."

        # --- Accessibility Checks ---
        accessibility_report_lines = []
        html_tag = soup.find('html')
        accessibility_report_lines.append(f"  - <html> 'lang' attribute: {'Present' if html_tag and html_tag.has_attr('lang') else 'MISSING'}")
        images = soup.find_all('img')
        imgs_without_alt = sum(1 for img in images if not img.has_attr('alt') or not img['alt'].strip())
        accessibility_report_lines.append(f"  - Images missing 'alt' attribute: {imgs_without_alt} of {len(images)}")
        inputs = soup.find_all(['input', 'textarea', 'select'])
        inputs_needing_labels = [i for i in inputs if i.get('type') not in ('hidden', 'submit', 'reset', 'button')]
        inputs_without_labels = 0
        for inp in inputs_needing_labels:
            if not (inp.find_parent('label') or (inp.has_attr('id') and soup.find('label', attrs={'for': inp['id']}))):
                inputs_without_labels += 1
        accessibility_report_lines.append(f"  - Form inputs missing a <label>: {inputs_without_labels} of {len(inputs_needing_labels)}")
        vague_link_texts = ["click here", "read more", "learn more", "here", "link"]
        vague_links_found = [f"'{a.get_text(strip=True)}'" for a in soup.find_all('a', href=True) if a.get_text(strip=True).lower() in vague_link_texts]
        if vague_links_found:
            accessibility_report_lines.append(f"  - Vague link text found: {', '.join(vague_links_found)}")
        accessibility_report = "\n".join(accessibility_report_lines)

        # --- Color Contrast Check ---
        contrast_fail_lines = []
        # Check all elements that have text and an inline style attribute
        elements_with_text = soup.find_all(text=lambda t: t.strip() != "")
        for text_node in elements_with_text:
            el = text_node.parent
            fg_color_str = get_style_property(el, 'color') or 'black' # Default text color
            bg_color_str = get_effective_background_color(el)
            
            fg_rgb = parse_color_to_rgb(fg_color_str)
            bg_rgb = parse_color_to_rgb(bg_color_str)
            
            if fg_rgb and bg_rgb:
                ratio = calculate_contrast_ratio(fg_rgb, bg_rgb)
                if ratio < 4.5:
                    text_preview = text_node.strip()[:40]
                    fail_msg = (
                        f"  - FAIL: <{el.name}> with text \"{text_preview}...\"\n"
                        f"    - Ratio: {ratio:.2f}:1 (Text: '{fg_color_str}', BG: '{bg_color_str}')"
                    )
                    if fail_msg not in contrast_fail_lines: # Avoid duplicate messages
                        contrast_fail_lines.append(fail_msg)
        
        contrast_report = "\n".join(contrast_fail_lines) if contrast_fail_lines else "  - No major contrast issues found in inline styles."

        # --- Resource Links ---
        external_links = [a['href'] for a in soup.find_all('a', href=lambda href: href and href.startswith('http'))]
        scripts = [s['src'] for s in soup.find_all('script', src=True)]
        resource_report_lines = ["  - External Links:"] + ([f"    - {link}" for link in external_links] if external_links else ["    - None found."])
        resource_report_lines.append("  - External Scripts:")
        resource_report_lines.extend([f"    - {src}" for src in scripts] if scripts else ["    - None found."])
        resource_report = "\n".join(resource_report_lines)

        # --- Build Final Report ---
        report = f"""
--- HTML Analysis for: {file_path.name} ---
Page Title: {title}

Tag Count ({len(all_tags)} total):
{tag_report}

Unique Inline Style Properties Used ({len(unique_style_properties)}):
{style_report}

Accessibility Quick Check:
{accessibility_report}

Color Contrast Check (WCAG AA Standard):
{contrast_report}

External Resources:
{resource_report}
--------------------------------------------------
"""
        return report

    except Exception as e:
        return f"\n[!] Could not analyze HTML file '{file_path.name}'. Reason: {e}\n"


class App(tk.Tk):
    """The main GUI application window."""
    def __init__(self):
        super().__init__()
        self.title("Grader's Unzip & Launch Tool")
        self.geometry("700x500")

        self.watch_path = tk.StringVar(value=str(Path.home() / "Downloads"))
        self.observer = None
        self.message_queue = queue.Queue()

        self.create_widgets()
        self.process_queue()

        self.protocol("WM_DELETE_WINDOW", self.on_closing)

    def create_widgets(self):
        control_frame = tk.Frame(self, padx=10, pady=10)
        control_frame.pack(fill=tk.X)
        tk.Label(control_frame, text="Folder to Watch:").pack(side=tk.LEFT, padx=(0, 5))
        path_entry = tk.Entry(control_frame, textvariable=self.watch_path, state='readonly')
        path_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        browse_button = tk.Button(control_frame, text="Browse...", command=self.select_folder)
        browse_button.pack(side=tk.LEFT, padx=(5, 10))
        self.start_button = tk.Button(control_frame, text="Start Watching", command=self.start_watching, bg="#4CAF50", fg="white")
        self.start_button.pack(side=tk.LEFT)
        self.stop_button = tk.Button(control_frame, text="Stop Watching", command=self.stop_watching, state=tk.DISABLED, bg="#f44336", fg="white")
        self.stop_button.pack(side=tk.LEFT, padx=(5, 0))
        log_frame = tk.Frame(self, padx=10)
        log_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        tk.Label(log_frame, text="Activity Log:").pack(anchor=tk.W)
        self.log_area = scrolledtext.ScrolledText(log_frame, wrap=tk.WORD, state='disabled')
        self.log_area.pack(fill=tk.BOTH, expand=True)

    def log(self, message):
        self.log_area.config(state='normal')
        self.log_area.insert(tk.END, message + "\n")
        self.log_area.config(state='disabled')
        self.log_area.see(tk.END)

    def select_folder(self):
        folder_selected = filedialog.askdirectory()
        if folder_selected:
            self.watch_path.set(folder_selected)

    def start_watching(self):
        path_str = self.watch_path.get()
        if not Path(path_str).exists():
            messagebox.showerror("Error", "The selected path does not exist.")
            return
        self.log(f"[*] Watching for new .zip files in: {path_str}")
        event_handler = ZipFileHandler(self.message_queue)
        self.observer = Observer()
        self.observer.schedule(event_handler, path_str, recursive=False)
        self.observer.start()
        self.start_button.config(state=tk.DISABLED)
        self.stop_button.config(state=tk.NORMAL)

    def stop_watching(self):
        if self.observer and self.observer.is_alive():
            self.observer.stop()
            self.observer.join()
        self.log("[*] Observer stopped.")
        self.start_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.DISABLED)

    def on_closing(self):
        self.stop_watching()
        self.destroy()

    def process_queue(self):
        try:
            message_type, data = self.message_queue.get_nowait()
            if message_type == "log":
                self.log(data)
            elif message_type == "choose_file":
                base_path, html_files = data
                self.show_file_chooser(base_path, html_files)
        except queue.Empty:
            pass
        self.after(100, self.process_queue)

    def show_file_chooser(self, base_path, html_files):
        dialog = tk.Toplevel(self)
        dialog.title("Choose HTML File")
        dialog.geometry("400x300")
        tk.Label(dialog, text="Multiple HTML files found. Please choose one to open:").pack(pady=10)
        listbox = tk.Listbox(dialog)
        listbox.pack(fill=tk.BOTH, expand=True, padx=10)
        for file in html_files:
            listbox.insert(tk.END, file.name)
            
        def on_open():
            selected_indices = listbox.curselection()
            if selected_indices:
                chosen_file = html_files[selected_indices[0]]
                self.log(f"    -> User chose to open '{chosen_file.name}'...")
                report = generate_html_analysis_report(chosen_file)
                self.log(report)
                webbrowser.open(chosen_file.as_uri())
                dialog.destroy()
            else:
                messagebox.showwarning("No Selection", "Please select a file from the list.", parent=dialog)
        
        open_button = tk.Button(dialog, text="Open Selected File", command=on_open)
        open_button.pack(pady=10)
        dialog.transient(self)
        dialog.grab_set()
        self.wait_window(dialog)

class ZipFileHandler(FileSystemEventHandler):
    def __init__(self, message_queue):
        self.queue = message_queue
        self.processed_files = set()

    def on_created(self, event):
        self.handle_event(event)

    def on_modified(self, event):
        self.handle_event(event)

    def handle_event(self, event):
        if event.is_directory: return
        file_path = Path(event.src_path)
        if file_path in self.processed_files: return
        if file_path.suffix.lower() == '.zip':
            self.processed_files.add(file_path)
            self.queue.put(("log", f"[DEBUG] Processing '{file_path.name}'..."))
            threading.Thread(target=self.process_zip_file, args=(file_path,)).start()

    def process_zip_file(self, zip_path):
        self.queue.put(("log", f"\n[+] New zip file detected: {zip_path.name}"))
        time.sleep(1)
        extract_path = zip_path.with_suffix('')
        try:
            os.makedirs(extract_path, exist_ok=True)
            self.queue.put(("log", f"    -> Unzipping to: {extract_path}"))
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(extract_path)
            self.queue.put(("log", "    -> Unzip complete."))
            self.find_and_open_html(extract_path)
        except zipfile.BadZipFile:
            self.queue.put(("log", f"[!] Error: '{zip_path.name}' is corrupted."))
        except Exception as e:
            self.queue.put(("log", f"[!] An unexpected error occurred: {e}"))

    def find_and_open_html(self, base_path):
        # Find all HTML files, but filter out any in hidden directories (like .git or __MACOSX)
        all_html_files = base_path.rglob('*.html')
        html_files = [f for f in all_html_files if not any(part.startswith('.') for part in f.relative_to(base_path).parts)]

        if not html_files:
            self.queue.put(("log", "[!] No valid HTML files found (hidden files are ignored)."))
            return
        
        index_file = next((f for f in html_files if f.name.lower() == 'index.html'), None)
        file_to_open = index_file if index_file else (html_files[0] if len(html_files) == 1 else None)
        
        if file_to_open:
            self.queue.put(("log", f"    -> Found primary HTML file: '{file_to_open.name}'."))
            report = generate_html_analysis_report(file_to_open)
            self.queue.put(("log", report))
            self.queue.put(("log", "    -> Opening file in browser..."))
            webbrowser.open(file_to_open.as_uri())
        elif html_files:
            self.queue.put(("log", "\n[?] Multiple HTML files found. Awaiting user selection..."))
            self.queue.put(("choose_file", (base_path, html_files)))

if __name__ == "__main__":
    app = App()
    app.mainloop()
