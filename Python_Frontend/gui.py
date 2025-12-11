import tkinter as tk
import winsound 
from tkinter import messagebox
import json
import os
import subprocess
import datetime
from tkinter import ttk

BG_COLOR = "#020202"
PANEL_COLOR = "#101010"
SLOT_BG = "#202020"
SLOT_HOVER = "#004000"
ACCENT_COLOR = "#00FF00" 
TEXT_COLOR = "#33FF33"
SECONDARY_TEXT_COLOR = "#00AA00"
BTN_COLOR = "#003300"    
BTN_HOVER = "#009900"    
BTN_DROP_COLOR = "#660000" 
BTN_DROP_HOVER = "#FF3333" 
LOG_BG = "#000000"
LOG_TEXT_COLOR = "#00FF00"

INV_ROWS = 5
INV_COLS = 5
SLOT_SIZE = 64

class ToolTip(object):
    def __init__(self, widget):
        self.widget = widget
        self.tipwindow = None

    def showtip(self, text):
        if self.tipwindow or not text: return
        
        x = self.widget.winfo_rootx() + 20
        y = self.widget.winfo_rooty() + self.widget.winfo_height() + 5

        self.tipwindow = tw = tk.Toplevel(self.widget)
        tw.wm_overrideredirect(1)
        tw.wm_geometry("+%d+%d" % (x, y))
        
        label = tk.Label(tw, text=text, justify=tk.LEFT,
                         background="#111111", fg=TEXT_COLOR, relief=tk.SOLID, borderwidth=1,
                         font=("Consolas", 9))
        label.pack(ipadx=1)

    def hidetip(self):
        if self.tipwindow:
            self.tipwindow.destroy()
            self.tipwindow = None

def CreateToolTip(widget, text_getter):
    toolTip = ToolTip(widget)
    widget.bind('<Enter>', lambda e: toolTip.showtip(text_getter()))
    widget.bind('<Leave>', lambda e: toolTip.hidetip())

def play_sound(sound_type):
    try:
        if sound_type == "click":
            winsound.Beep(700, 50) 
        elif sound_type == "error":
            winsound.Beep(200, 300) 
        elif sound_type == "success":
            winsound.Beep(1000, 100)
            winsound.Beep(1500, 100)
    except: pass

# --- ГОЛОВНИЙ КЛАС ПРОГРАМИ ---
class InventoryApp(tk.Tk):
    
    def __init__(self):
        super().__init__()
        self.title("RPG Inventory System")
        self.geometry("1000x800") 
        self.configure(bg=BG_COLOR)
        
        self.selected_index = -1 
        self.image_cache = {} 
        self.slot_widgets = [] 
        self.slot_data = []    
        
        self.load_images_to_cache()
        
        # --- СПИСОК РЕЦЕПТІВ ---
        self.recipes = [
            # Базові матеріали
            {"name": "Stick",         "desc": "2 Wood",             "cmd": "Stick"},
            {"name": "Torch (x4)",    "desc": "1 Stick, 1 Coal",    "cmd": "Torch"},
            
            # Інструменти
            {"name": "Axe",           "desc": "3 Wood",             "cmd": "Axe"},
            {"name": "Pickaxe",       "desc": "2 Stick, 3 Iron",    "cmd": "Iron Pickaxe"},
            
            # Зброя
            {"name": "Wood Sword",    "desc": "2 Wood",             "cmd": "Sword"},
            {"name": "Gold Sword",    "desc": "1 Stick, 2 Gold",    "cmd": "Gold Sword"},
            {"name": "Diamond Sword", "desc": "1 Stick, 2 Dia",     "cmd": "Diamond Sword"},
            {"name": "Bow",           "desc": "3 Stick, 2 String",  "cmd": "Bow"},
            
            # Броня
            {"name": "Leather Helmet","desc": "5 Leather",          "cmd": "Leather Helmet"},
            
            # Їжа
            {"name": "Bread",         "desc": "3 Wheat",            "cmd": "Bread"},
            {"name": "Stew",          "desc": "2 Mushr, 1 Bowl",    "cmd": "Stew"},
            {"name": "Golden Apple",  "desc": "1 Apple, 8 Gold",    "cmd": "Golden Apple"}
        ]
        
        # Список для адмінки (спавн ресурсів)
        self.cheat_items = [
            "Wood", "Stone", "Iron Ore", "Diamond", "Coal", 
            "String", "Leather", "Gold Ingot", 
            "Apple", "Wheat", "Mushroom", "Bowl"
        ]
        
        self.setup_ui()
        self.run_cpp_backend() 
        self.full_refresh()
        self.log_message("System initialized. UI ready.", initial=True)

    def load_images_to_cache(self):
        # Список картинок
        image_files = [
            "wood.png", "stone.png", "iron_ore.png", "diamond.png", 
            "coal.png", "string.png", "leather.png", "gold_ingot.png",
            "stick.png", "axe.png", "sword.png", "wood_sword.png", "gold_sword.png",
            "diamond_sword.png", "iron_pickaxe.png", "bow.png",
            "apple.png", "bread.png", "steak.png", "potion.png", "golden_apple.png",
            "torch.png", "leather_helmet.png", "planks.png", "iron_ingot.png",
            "stone_sword.png", "iron_sword.png", "leather_boots.png", 
            "iron_chestplate.png", "stew.png", "wheat.png", "mushroom.png", "bowl.png", "gold_ore.png",
            "empty_slot.png"
        ]
        
        self.placeholder_img = tk.PhotoImage(width=SLOT_SIZE, height=SLOT_SIZE)
        self.image_cache["empty"] = self.placeholder_img
        
        if os.path.exists("img/empty_slot.png"):
             img = tk.PhotoImage(file="img/empty_slot.png")
             self.image_cache["empty_slot.png"] = img 
        
        for filename in image_files:
            path = f"img/{filename}"
            if os.path.exists(path):
                try:
                    img = tk.PhotoImage(file=path)
                    if img.width() > SLOT_SIZE:
                        img = img.subsample(int(img.width()/SLOT_SIZE), int(img.height()/SLOT_SIZE))
                    self.image_cache[path] = img
                    self.image_cache[filename] = img 
                except: pass

    # --- ІНТЕРФЕЙС ---
    def setup_ui(self):
        log_container = tk.Frame(self, bg=PANEL_COLOR)
        log_container.pack(side="bottom", fill="x", padx=30, pady=(0, 20))
        
        tk.Label(log_container, text="SYSTEM LOG", bg=PANEL_COLOR, fg=SECONDARY_TEXT_COLOR, font=("Consolas", 9, "bold")).pack(anchor="w", padx=5)
        self.console_log = tk.Text(log_container, height=6, bg=LOG_BG, fg=LOG_TEXT_COLOR, font=("Consolas", 10), state="disabled", bd=0, relief="flat", wrap="word")
        self.console_log.pack(side="left", fill="both", expand=True, padx=5, pady=5)
        
        log_scrollbar = tk.Scrollbar(log_container, command=self.console_log.yview, bg=PANEL_COLOR)
        log_scrollbar.pack(side="right", fill="y")
        self.console_log.config(yscrollcommand=log_scrollbar.set)

        top_container = tk.Frame(self, bg=BG_COLOR)
        top_container.pack(side="top", fill="both", expand=True, padx=20, pady=(20, 10))

        left = tk.Frame(top_container, bg=PANEL_COLOR)
        left.pack(side="left", fill="both", expand=True, padx=10)
      
        char_panel = tk.Frame(left, bg=SLOT_BG, pady=10, padx=10)
        char_panel.pack(fill="x", pady=(0, 10))
        tk.Label(char_panel, text="CHARACTER STATUS", bg=SLOT_BG, fg=ACCENT_COLOR, font=("Consolas", 12, "bold")).pack(anchor="w")
        
        hp_frame = tk.Frame(char_panel, bg=SLOT_BG)
        hp_frame.pack(fill="x", pady=5)
        self.lbl_hp = tk.Label(hp_frame, text="100/100", bg="#000000", fg=TEXT_COLOR, font=("Consolas", 10, "bold"), width=15)
        tk.Label(hp_frame, text="HP :", bg=SLOT_BG, fg=TEXT_COLOR).pack(side="left")
        self.lbl_hp.pack(side="left", fill="x", expand=True)

        dmg_frame = tk.Frame(char_panel, bg=SLOT_BG)
        dmg_frame.pack(fill="x")
        self.lbl_dmg = tk.Label(dmg_frame, text="1", bg="#000000", fg=TEXT_COLOR, font=("Consolas", 10, "bold"), width=15)
        tk.Label(dmg_frame, text="DMG:", bg=SLOT_BG, fg=TEXT_COLOR).pack(side="left")
        self.lbl_dmg.pack(side="left", fill="x", expand=True)

        tk.Label(left, text="INVENTORY GRID", bg=PANEL_COLOR, fg=ACCENT_COLOR, font=("Consolas", 16, "bold")).pack(pady=(10, 5))
        self.grid_frame = tk.Frame(left, bg=PANEL_COLOR)
        self.grid_frame.pack()
        self.slot_widgets = []
        
        for row in range(INV_ROWS):
            for col in range(INV_COLS):
                index = row * INV_COLS + col
                canvas = tk.Canvas(self.grid_frame, width=SLOT_SIZE, height=SLOT_SIZE, bg=SLOT_BG, highlightthickness=0, relief="flat")
                canvas.bind('<Button-1>', lambda e, i=index: self.on_slot_click(i)) 
                canvas.bind('<Button-3>', lambda e, i=index: self.on_right_click(i)) 
                canvas.bind('<Enter>', lambda e, i=index: self.on_slot_enter(i))
                canvas.bind('<Leave>', lambda e, i=index: self.on_slot_leave(i))
                CreateToolTip(canvas, lambda i=index: self.get_tooltip_text(i))
                canvas.grid(row=row, column=col, padx=2, pady=2)
                self.slot_widgets.append(canvas)

        # Панель управління (кнопки USE, DROP, SORT)
        controls_panel = tk.Frame(left, bg=BG_COLOR, bd=1, relief="solid", highlightbackground=ACCENT_COLOR)
        controls_panel.pack(fill="x", pady=(15, 0))
        controls_inner = tk.Frame(controls_panel, bg=SLOT_BG)
        controls_inner.pack(fill="both", expand=True, padx=2, pady=2)
        
        tk.Label(controls_inner, text="CONTROL MODULE", bg=SLOT_BG, fg=SECONDARY_TEXT_COLOR, font=("Consolas", 9, "bold")).pack(pady=(5,0))

        act_row = tk.Frame(controls_inner, bg=SLOT_BG)
        act_row.pack(fill="x", pady=5)
        self.make_btn_styled(act_row, "USE SELECTED", self.on_use_btn, BTN_COLOR, BTN_HOVER).pack(side="left", fill="x", expand=True, padx=2)
        self.make_btn_styled(act_row, "DROP ITEM", self.on_drop_btn, BTN_DROP_COLOR, BTN_DROP_HOVER).pack(side="left", fill="x", expand=True, padx=2)
        
        tk.Frame(controls_inner, bg=PANEL_COLOR, height=1).pack(fill="x", padx=5, pady=2)

        sort_row = tk.Frame(controls_inner, bg=SLOT_BG)
        sort_row.pack(fill="x", pady=5)
        tk.Label(sort_row, text="SORTING:", bg=SLOT_BG, fg=SECONDARY_TEXT_COLOR).pack(side="left", padx=5)
        self.make_btn_styled(sort_row, "NAME", lambda: self.on_sort_click("name"), BTN_COLOR, BTN_HOVER).pack(side="left", fill="x", expand=True)
        self.make_btn_styled(sort_row, "TYPE", lambda: self.on_sort_click("type"), BTN_COLOR, BTN_HOVER).pack(side="left", fill="x", expand=True)
        self.make_btn_styled(sort_row, "WEIGHT", lambda: self.on_sort_click("weight"), BTN_COLOR, BTN_HOVER).pack(side="left", fill="x", expand=True)

        # === ПРАВА КОЛОНКА (КРАФТ ЗІ СКРОЛОМ) ===
        right = tk.Frame(top_container, bg=PANEL_COLOR)
        right.pack(side="right", fill="both", expand=True, padx=10)

        tk.Label(right, text="CRAFTING MENU", bg=PANEL_COLOR, fg=ACCENT_COLOR, font=("Consolas", 16, "bold")).pack(pady=10)

        # Пошук
        search_fr = tk.Frame(right, bg=PANEL_COLOR)
        search_fr.pack(fill="x", padx=20)
        tk.Label(search_fr, text="Search:", bg=PANEL_COLOR, fg=SECONDARY_TEXT_COLOR).pack(anchor="w")
        self.search_var = tk.StringVar()
        self.search_var.trace("w", self.update_recipes)
        tk.Entry(search_fr, textvariable=self.search_var, bg=SLOT_BG, fg=TEXT_COLOR, font=("Consolas", 10)).pack(fill="x", ipady=3)

        # 3. АДМІНКА 
        admin_frame = tk.Frame(right, bg=PANEL_COLOR)
        admin_frame.pack(side="bottom", fill="x", pady=10, padx=20)
        tk.Button(admin_frame, text="[ ADMIN PANEL ]", bg="#222", fg="orange", font=("Consolas", 9), command=self.open_admin_panel).pack(fill="x")

        scroll_container = tk.Frame(right, bg=PANEL_COLOR)
        scroll_container.pack(side="top", fill="both", expand=True, padx=5, pady=10)

        self.canvas_scroll = tk.Canvas(scroll_container, bg=PANEL_COLOR, highlightthickness=0)
        scrollbar = tk.Scrollbar(scroll_container, orient="vertical", command=self.canvas_scroll.yview)
        
        self.recipes_inner_frame = tk.Frame(self.canvas_scroll, bg=PANEL_COLOR)

        self.recipes_inner_frame.bind("<Configure>", lambda e: self.canvas_scroll.configure(scrollregion=self.canvas_scroll.bbox("all")))
        self.canvas_window = self.canvas_scroll.create_window((0, 0), window=self.recipes_inner_frame, anchor="nw")
        
        self.canvas_scroll.bind("<Configure>", lambda e: self.canvas_scroll.itemconfig(self.canvas_window, width=e.width))

        self.canvas_scroll.configure(yscrollcommand=scrollbar.set)
        
        self.canvas_scroll.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        self.canvas_scroll.bind_all("<MouseWheel>", self._on_mousewheel)

        self.update_recipes()

    def run_cpp_backend(self, cmd_data=None):
        try:
            if cmd_data:
                with open("command.json", "w") as f: json.dump(cmd_data, f)
            
            si = subprocess.STARTUPINFO()
            si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            
            subprocess.run(["./app.exe"], check=True, startupinfo=si)
            
            if cmd_data and os.path.exists("command.json"): os.remove("command.json")
            
        except Exception as e: self.log_message(f"Error executing C++: {e}")

    def full_refresh(self):
        if not os.path.exists("inventory_state.json"): return
        try:
            with open("inventory_state.json", "r") as f: data = json.load(f)
        except Exception as e:
            self.log_message(f"JSON Load Error: {e}")
            return
        
        if "player" in data:
            hp = data["player"].get("hp", 0)
            max_hp = data["player"].get("max_hp", 100)
            dmg = data["player"].get("damage", 1)
            self.lbl_hp.config(text=f"{hp}/{max_hp}")
            self.lbl_dmg.config(text=f"{dmg}")

        if "message" in data and data["message"]:
             self.log_message(data["message"])

        self.slot_data = data.get("items", [])
        
        if self.selected_index >= len(self.slot_data) and len(self.slot_data) > 0: self.selected_index = len(self.slot_data) - 1
        elif len(self.slot_data) == 0: self.selected_index = -1

        for i, canvas in enumerate(self.slot_widgets):
            bg_color = ACCENT_COLOR if i == self.selected_index else SLOT_BG
            canvas.config(bg=bg_color)
            canvas.delete("all") 

            img = self.image_cache.get("empty_slot.png", self.placeholder_img)
            count_txt = ""
            
            if i < len(self.slot_data):
                item = self.slot_data[i]
                icon_key = item.get("icon", "")
                
                if icon_key in self.image_cache: 
                    img = self.image_cache[icon_key]
                elif os.path.basename(icon_key) in self.image_cache:
                    img = self.image_cache[os.path.basename(icon_key)]

                count = item.get("count", 1)
                if count > 1: count_txt = str(count)

            canvas.create_image(SLOT_SIZE//2, SLOT_SIZE//2, image=img, anchor="center")

            if count_txt:
                canvas.create_text(SLOT_SIZE-3, SLOT_SIZE-3, text=count_txt, fill="black", font=("Consolas", 10, "bold"), anchor="se")
                canvas.create_text(SLOT_SIZE-1, SLOT_SIZE-1, text=count_txt, fill="black", font=("Consolas", 10, "bold"), anchor="se")
                canvas.create_text(SLOT_SIZE-2, SLOT_SIZE-2, text=count_txt, fill="#FFFF00", font=("Consolas", 10, "bold"), anchor="se")

    def update_recipes(self, *args):
        # Очищення списку рецептів перед оновленням
        for w in self.recipes_inner_frame.winfo_children(): w.destroy()
        
        txt = self.search_var.get().lower()
        for r in self.recipes:
            if txt in r["name"].lower():
                f = tk.Frame(self.recipes_inner_frame, bg=SLOT_BG, pady=2, bd=1, relief="solid")
                f.pack(fill="x", pady=2, padx=2)
                
                btn = self.make_btn_styled(f, "CRAFT", lambda c=r["cmd"]: self.on_craft(c), BTN_COLOR, BTN_HOVER)
                btn.pack(side="right", padx=5)
                btn.config(font=("Consolas", 8, "bold"), pady=2)

                tk.Label(f, text=r["name"], bg=SLOT_BG, fg=TEXT_COLOR, font=("Consolas", 9, "bold")).pack(anchor="w", padx=5)
                tk.Label(f, text=r["desc"], bg=SLOT_BG, fg=SECONDARY_TEXT_COLOR, font=("Consolas", 8)).pack(anchor="w", padx=5)

    def log_message(self, message, initial=False):
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        full_msg = f"[{timestamp}] > {message}\n"
        
        self.console_log.config(state="normal")
        self.console_log.insert(tk.END, full_msg)
        
        self.console_log.tag_config("normal", foreground=LOG_TEXT_COLOR)
        self.console_log.tag_config("warning", foreground="#FFD700") 
        self.console_log.tag_config("error", foreground="#FF3333")   
        self.console_log.tag_config("success", foreground="#00FF00") 

        line_index = "end-2c linestart"
        
        if "Fail" in message or "Need" in message or "Missing" in message:
            self.console_log.tag_add("warning", line_index, "end-1c")
            play_sound("error")
        elif "Error" in message:
            self.console_log.tag_add("error", line_index, "end-1c")
            play_sound("error")
        elif "Success" in message or "Crafted" in message:
            self.console_log.tag_add("success", line_index, "end-1c")
            play_sound("success")
        else:
            self.console_log.tag_add("normal", line_index, "end-1c")

        self.console_log.see(tk.END)
        self.console_log.config(state="disabled")

    def make_btn_styled(self, parent, text, cmd, bg_color, hover_color):
        btn = tk.Button(parent, text=text, bg=bg_color, fg=TEXT_COLOR, font=("Consolas", 10, "bold"), 
                        relief="flat", bd=0, command=cmd, pady=5, cursor="hand2")
        def on_enter(e):
            btn.config(bg=hover_color, highlightbackground=ACCENT_COLOR, highlightthickness=1)
        def on_leave(e):
            btn.config(bg=bg_color, highlightbackground=bg_color, highlightthickness=0)
        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)
        return btn

    def open_admin_panel(self):
        win = tk.Toplevel(self)
        win.title("Admin")
        win.geometry("300x250")
        win.configure(bg=PANEL_COLOR)
        
        tk.Label(win, text="SPAWN ITEM", bg=PANEL_COLOR, fg=ACCENT_COLOR, font=("Consolas", 14, "bold")).pack(pady=10)
        tk.Label(win, text="Item:", bg=PANEL_COLOR, fg="white").pack()
        
        item_var = tk.StringVar()
        cb = ttk.Combobox(win, textvariable=item_var, values=self.cheat_items, state="readonly")
        cb.current(0)
        cb.pack(pady=5)
        
        tk.Label(win, text="Count:", bg=PANEL_COLOR, fg="white").pack()
        scale = tk.Scale(win, from_=1, to=30, orient=tk.HORIZONTAL, bg=PANEL_COLOR, fg="white", highlightthickness=0)
        scale.pack(pady=5, fill="x", padx=20)
        
        def add_action():
            self.run_cpp_backend({"command": "add_item", "name": item_var.get(), "count": scale.get()})
            self.full_refresh()
            win.destroy()
            
        tk.Button(win, text="ADD", bg=BTN_COLOR, fg="white", command=add_action).pack(pady=15)

    def on_slot_enter(self, index):
        if index != self.selected_index: self.slot_widgets[index].config(bg=SLOT_HOVER)
        play_sound("click") 

    def on_slot_leave(self, index):
        if index == self.selected_index: self.slot_widgets[index].config(bg=ACCENT_COLOR)
        else: self.slot_widgets[index].config(bg=SLOT_BG)

    def get_tooltip_text(self, index):
        if index < len(self.slot_data):
            item = self.slot_data[index]
            base_txt = f"{item['name']}\n{item.get('description', '')}\nType: {item['type']}\nWeight: {item['weight']}"
            val = item.get("value", 0)
            if val > 0:
                if item['type'] == "Weapon":
                    base_txt += f"\nDAMAGE: {val}"
                elif item['type'] in ["Food", "Potion"]:
                    base_txt += f"\nHEAL: +{val} HP"
            return base_txt
        return "Empty Slot"
    
    def on_slot_click(self, index):
        play_sound("click")
        old_index = self.selected_index
        self.selected_index = index
        if old_index != -1 and old_index < len(self.slot_widgets): self.slot_widgets[old_index].config(bg=SLOT_BG)
        if self.selected_index != -1 and self.selected_index < len(self.slot_widgets): self.slot_widgets[self.selected_index].config(bg=ACCENT_COLOR)
    
    def on_right_click(self, index):
        self.on_slot_click(index)
        self.run_cpp_backend({"command": "use_item", "index": index})
        self.full_refresh()

    def on_use_btn(self):
        if self.selected_index != -1: self.on_right_click(self.selected_index)

    def on_drop_btn(self):
        if self.selected_index != -1:
            self.run_cpp_backend({"command": "delete_item", "index": self.selected_index})
            self.full_refresh()
    
    def on_sort_click(self, sort_type):
        cmd = "sort_by_name"
        if sort_type == "type": cmd = "sort_by_type"
        elif sort_type == "weight": cmd = "sort_by_weight"
        self.run_cpp_backend({"command": cmd})
        self.full_refresh()
        
    def on_craft(self, item_name):
        self.run_cpp_backend({"command": "craft", "item_name": item_name})
        self.full_refresh()

    def _on_mousewheel(self, event):
        self.canvas_scroll.yview_scroll(int(-1*(event.delta/120)), "units")

if __name__ == "__main__":
    app = InventoryApp()
    app.mainloop()