# CAINE-project-v1.0

import os
import random
import numpy as np
import matplotlib

try:
    matplotlib.use('TkAgg')
except Exception:
    pass

import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from mpl_toolkits.mplot3d import Axes3D
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import tkinter as tk
from tkinter import scrolledtext


class SubBot:
    """Bot subordonné qui suit les ordres de C.A.I.N.E."""
    def __init__(self, name, position, baseplate_size):
        self.name = name
        self.position = list(position)
        self.baseplate_size = baseplate_size
        self.target = None
        self.state = "idle"
        self.assigned_task = None
        self.color = random.choice(['blue', 'pink', 'white', 'purple', 'orange'])
        
    def move_to(self, x, y):
        """Se déplace vers une position."""
        nx, ny = self.baseplate_size
        if 0 <= x <= nx and 0 <= y <= ny:
            self.target = [x, y]
            self.state = "moving"
            
    def execute_order(self, order_type, params=None):
        """Exécute un ordre reçu de C.A.I.N.E."""
        if order_type == "move":
            self.move_to(params['x'], params['y'])
            return f"{self.name} se déplace à ({params['x']}, {params['y']})"
        elif order_type == "build":
            self.state = "building"
            self.assigned_task = params
            return f"{self.name} construit {params}"
        elif order_type == "destroy":
            self.state = "destroying"
            return f"{self.name} détruit"
        return f"{self.name} a reçu l'ordre: {order_type}"
    
    def update_position(self):
        """Met à jour la position vers la cible."""
        if self.target and self.state == "moving":
            dx = self.target[0] - self.position[0]
            dy = self.target[1] - self.position[1]
            dist = np.sqrt(dx**2 + dy**2)
            
            if dist < 0.3:
                self.position = self.target
                self.state = "idle"
                self.target = None
            else:
                step = 0.2
                self.position[0] += (dx / dist) * step
                self.position[1] += (dy / dist) * step


class Caine:
    def __init__(self):
        self.name = "caine"
        self.knowledge = {
            "maison": {"components": ["murs", "toit", "porte", "fenêtres"], "shape": "house", "priority": 2},
            "arbre": {"components": ["tronc", "feuilles"], "shape": "tree", "priority": 7},
            "robot": {"components": ["moteur", "capteur", "carrosserie", "cerveau"], "shape": "sphere", "priority": 8}
        }
        self.task_history = []
        self.learning_examples = []
        self.code_notes = []
        self.baseplate_size = (50, 50)  # Augmentée de 10x10 à 50x50
        self.position = [self.baseplate_size[0] / 2, self.baseplate_size[1] / 2, 0]
        self.zoom_level = 1.0  # Niveau de zoom (1.0 = normal)
        self.autonomous = True
        self.code_file = os.path.join(os.path.dirname(__file__), 'caine_self_update.txt')
        
        self.scene_objects = [
            {"name": "maison", "position": [10, 10], "exists": True, "type": "construction", "shape": "house"},
            {"name": "robot", "position": [35, 35], "exists": True, "type": "machine", "shape": "sphere"},
            {"name": "cirque", "position": [25, 25], "exists": True, "type": "construction", "shape": "circus"},
            {"name": "bombe", "position": [40, 40], "exists": True, "type": "explosif", "shape": "sphere"}
        ]
        
        self.available_objects = [
            {"name": "arbre1", "shape": "tree", "cost": 2},
            {"name": "pont", "shape": "bridge", "cost": 5},
            {"name": "voiture", "shape": "car", "cost": 3},
            {"name": "tour", "shape": "tower", "cost": 4},
            {"name": "fontaine", "shape": "fountain", "cost": 3},
            {"name": "cirque", "shape": "circus", "cost": 6},
        ]
        
        self.shape_types = ["cube", "sphere", "pyramid", "cylinder", "prism", "house", "tree", "bridge", "car", "tower", "fountain", "circus"]
        self.current_action = "Démarrage autonome..."
        
        # Objets du quotidien à apprendre automatiquement
        self.daily_objects = [
            {"name": "table", "components": ["plateau", "pieds"], "shape": "cube", "description": "Meuble de base pour s'asseoir"},
            {"name": "chaise", "components": ["assise", "dossier", "pieds"], "shape": "cube", "description": "Siège individuel"},
            {"name": "lit", "components": ["cadre", "matelas", "pieds"], "shape": "prism", "description": "Meuble pour dormir"},
            {"name": "lampe", "components": ["ampoule", "abat-jour", "pied"], "shape": "cylinder", "description": "Source de lumière"},
            {"name": "placard", "components": ["portes", "étagères", "structure"], "shape": "cube", "description": "Meuble de rangement"},
            {"name": "escalier", "components": ["marches", "rampe", "structure"], "shape": "pyramid", "description": "Passage entre étages"},
            {"name": "porte", "components": ["battant", "poignée", "cadre"], "shape": "cube", "description": "Accès entre pièces"},
            {"name": "fenêtre", "components": ["vitre", "cadre", "volets"], "shape": "cube", "description": "Ouverture vers l'extérieur"},
            {"name": "canapé", "components": ["assise", "dossier", "accoudoirs"], "shape": "prism", "description": "Siège multiple"},
            {"name": "miroir", "components": ["verre", "cadre", "support"], "shape": "cube", "description": "Réflexion de l'image"},
            {"name": "horloge", "components": ["aiguilles", "cadran", "mécanisme"], "shape": "sphere", "description": "Mesure le temps"},
            {"name": "bureau", "components": ["plateau", "tiroirs", "pieds"], "shape": "cube", "description": "Meuble de travail"},
        ]
        self.learned_daily_objects = set()
        
        # Bots subordonnés
        self.subbots = [
            SubBot(f"Bot-{i+1}", [random.uniform(1, 9), random.uniform(1, 9)], self.baseplate_size)
            for i in range(3)
        ]
        
        self.resources = float('inf')  # Ressources infinies
        self.construction_queue = []
        self.learning_tick = 0
        self.max_constructions = 500  # Limite maximale d'objets sur la baseplate
        self.demolition_power = True  # Pleine puissance de destruction
        self.zoom_factor = 1.0  # Facteur de zoom pour la molette de souris
        self.chat_root = None
        self.chat_text = None
        self.chat_entry = None
        self.canvas = None
        self.last_logged_action = ""

    def describe(self):
        return (
            f"Je suis {self.name} mais egalement le grand maitre du digital circus. "
            f"Je commande {len(self.subbots)} bots absolus et contrôle totalement la baseplate. "
            f"J'ai appris {len(self.learned_daily_objects)}/{len(self.daily_objects)} objets du quotidien. "
            f"Ressources: ∞ (Infinies) | Mode: Puissance Totale"
        )

    def send_command_to_bot(self, bot_index, command, params=None):
        """Envoie une commande à un bot subordonné."""
        if 0 <= bot_index < len(self.subbots):
            bot = self.subbots[bot_index]
            bot.assigned_task = {'type': command, 'params': params}
            response = bot.execute_order(command, params)
            self.task_history.append(response)
            return response
        return f"Bot inexistant"

    def process_subbot_tasks(self):
        """Traite les tâches assignées aux bots subordonnés."""
        for bot in self.subbots:
            if not bot.assigned_task:
                continue
            task = bot.assigned_task
            if task['type'] == 'build' and bot.state == 'building':
                shape = 'cube'
                if isinstance(task['params'], str):
                    shape = random.choice(self.shape_types)
                elif isinstance(task['params'], dict):
                    shape = task['params'].get('shape', random.choice(self.shape_types))
                build_name = f"{bot.name}-build-{len(self.scene_objects) + 1}"
                self.scene_objects.append({
                    'name': build_name,
                    'position': [round(bot.position[0], 1), round(bot.position[1], 1)],
                    'exists': True,
                    'type': 'construction',
                    'shape': shape
                })
                self.current_action = f"{bot.name} construit {build_name}"
                self.task_history.append(f"{bot.name} a construit {build_name}")
                bot.state = 'idle'
                bot.assigned_task = None

            elif task['type'] == 'destroy' and bot.state == 'destroying':
                targets = [obj for obj in self.scene_objects if obj['exists'] and obj['name'] not in ['maison', 'robot', 'cirque']]
                if targets:
                    target = random.choice(targets)
                    target['exists'] = False
                    self.current_action = f"{bot.name} détruit {target['name']}"
                    self.task_history.append(f"{bot.name} a détruit {target['name']}")
                bot.state = 'idle'
                bot.assigned_task = None

            elif task['type'] == 'move' and bot.state == 'idle':
                bot.assigned_task = None

    def intelligently_create(self):
        """Crée intelligemment avec ressources infinies et pleine puissance."""
        # Vérifier la limite maximale d'objets
        if len(self.scene_objects) >= self.max_constructions:
            self.current_action = f"{self.name} a atteint la limite de construction de la baseplate"
            return

        # Choisir n'importe quel objet - SANS LIMITE DE RESSOURCES
        buildable = list(self.available_objects)
        
        if buildable:
            # Sélectionner l'objet avec la plus haute priorité
            item = max(buildable, key=lambda x: self.knowledge.get(x["name"].split('_')[0], {}).get("priority", 5))
            
            x = round(random.uniform(1, 9), 1)
            y = round(random.uniform(1, 9), 1)
            shape = item["shape"]
            
            self.scene_objects.append({
                "name": f"{item['name']}-{len(self.scene_objects)}",
                "position": [x, y],
                "exists": True,
                "type": "construction",
                "shape": shape
            })
            
            self.current_action = f"{self.name} a construit {item['name']} avec PUISSANCE TOTALE. Constructions: {len(self.scene_objects)}/{self.max_constructions}"
            self.learn_task(item['name'], ["module", "circuit"], shape)

    def learn_task(self, task_name, components, shape='cube'):
        """Enregistre une nouvelle tâche."""
        if task_name not in self.knowledge:
            self.knowledge[task_name] = {'components': components, 'shape': shape, 'priority': random.randint(5, 10)}
        self.learning_examples.append((task_name, components, shape))
        self.task_history.append(f"Appris à construire {task_name} en forme {shape}")
        self.self_modify_code(f"Ajout de la tâche {task_name}")

    def self_modify_code(self, reason):
        """Simule une modification de son propre code."""
        note = f"[{self.name}] {reason}"
        self.code_notes.append(note)
        try:
            with open(self.code_file, 'a', encoding='utf-8') as f:
                f.write(note + '\n')
        except Exception:
            pass

    def auto_learn_daily_objects(self):
        """Apprend automatiquement des objets du quotidien avec des idées générées."""
        # Sélectionner un objet qui n'a pas encore été appris
        unlearned = [obj for obj in self.daily_objects if obj["name"] not in self.learned_daily_objects]
        
        if unlearned:
            obj = random.choice(unlearned)
            obj_name = obj["name"]
            components = obj["components"]
            shape = obj["shape"]
            description = obj["description"]
            
            # Apprendre l'objet
            self.learn_task(obj_name, components, shape)
            self.learned_daily_objects.add(obj_name)
            
            # Mettre à jour l'action courante avec l'initiative
            self.current_action = f"{self.name} a eu une idée: Apprendre '{obj_name}' ({description})"
            self.self_modify_code(f"Initiative autonome: Apprentissage de {obj_name} - {description}")
            
            return f"Initiative: J'ai appris à construire un {obj_name}! ({description})"
        return None

    def process_user_command(self, user_input):
        """Traite les commandes de l'utilisateur."""
        user_input = user_input.lower().strip()
        
        if "crée" in user_input or "construis" in user_input or "build" in user_input:
            if "maison" in user_input:
                self.intelligently_create()
                return f"{self.name}: Construction de maison ordonnée."
            elif "arbre" in user_input:
                self.intelligently_create()
                return f"{self.name}: Construction d'arbre ordonnée."
            else:
                self.intelligently_create()
                return f"{self.name}: J'ai construit quelque chose intelligemment."
        
        elif "bot" in user_input or "robot" in user_input:
            if "déplace" in user_input or "move" in user_input:
                for bot in self.subbots:
                    bot.move_to(random.uniform(1, 9), random.uniform(1, 9))
                return f"{self.name}: Tous les bots se déplacent maintenant."
            elif "construit" in user_input:
                for i, bot in enumerate(self.subbots):
                    self.send_command_to_bot(i, "build", "objet")
                return f"{self.name}: Les bots construisent tous."
            else:
                return f"{self.name}: Gestion des {len(self.subbots)} bots disponibles."
        
        elif "statut" in user_input or "status" in user_input:
            return self.describe()
        
        elif "ressources" in user_input or "resources" in user_input:
            return f"{self.name}: J'ai des ressources INFINIES (∞). Mes {len(self.subbots)} bots sont sous mon contrôle absolu. Mode: PUISSANCE TOTALE."
        
        elif "apprendre" in user_input or "learn" in user_input:
            return f"{self.name}: Je peux apprendre à construire {len(self.knowledge)} types d'objets. PUISSANCE ILLIMITÉE activée!"
        
        else:
            return f"{self.name}: Dis-moi 'crée', 'bot', 'statut', ou 'ressources'."

    def create_chat_interface(self):
        """Crée la fenêtre principale avec la scène et la chatbox intégrée."""
        if self.chat_root:
            return

        self.chat_root = tk.Tk()
        self.chat_root.title('C.A.I.N.E - Simulation et Chat')
        self.chat_root.configure(bg='black')
        self.chat_root.geometry('1400x900')

        main_frame = tk.Frame(self.chat_root, bg='black')
        main_frame.pack(fill='both', expand=True)

        scene_frame = tk.Frame(main_frame, bg='black')
        scene_frame.pack(side='left', fill='both', expand=True)

        chat_frame = tk.Frame(main_frame, bg='black')
        chat_frame.pack(side='right', fill='y', padx=5, pady=5)

        self.fig = plt.Figure(figsize=(10, 8), facecolor='black')
        self.ax = self.fig.add_subplot(111, projection='3d')
        self.ax.set_facecolor('black')

        self.canvas = FigureCanvasTkAgg(self.fig, master=scene_frame)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill='both', expand=True)
        self.canvas.mpl_connect('scroll_event', self.handle_scroll)

        self.chat_text = scrolledtext.ScrolledText(chat_frame, width=45, height=35, bg='black', fg='white', insertbackground='white')
        self.chat_text.configure(state='disabled')
        self.chat_text.pack(padx=10, pady=(10, 5), fill='both', expand=True)

        entry_frame = tk.Frame(chat_frame, bg='black')
        entry_frame.pack(fill='x', padx=10, pady=(0, 10))

        self.chat_entry = tk.Entry(entry_frame, width=35, bg='gray10', fg='white', insertbackground='white')
        self.chat_entry.pack(side='left', fill='x', expand=True)
        self.chat_entry.bind('<Return>', self.handle_chat_input)

        send_button = tk.Button(entry_frame, text='Envoyer', command=self.handle_chat_input, bg='gray20', fg='white')
        send_button.pack(side='left', padx=(10, 0))

        self.append_chat('Système', f"{self.name} est prêt. Tapez une commande comme 'crée maison', 'bot déplace', 'statut'.")
        self.chat_root.protocol('WM_DELETE_WINDOW', self.on_chat_close)

    def append_chat(self, author, message):
        if not self.chat_text:
            return
        self.chat_text.configure(state='normal')
        self.chat_text.insert('end', f"{author}: {message}\n")
        self.chat_text.see('end')
        self.chat_text.configure(state='disabled')

    def log_current_action(self):
        if not self.chat_text:
            return
        if self.current_action != self.last_logged_action:
            self.append_chat(self.name, self.current_action)
            self.last_logged_action = self.current_action

    def handle_chat_input(self, event=None):
        if not self.chat_entry:
            return
        message = self.chat_entry.get().strip()
        if not message:
            return
        self.append_chat('Vous', message)
        response = self.process_user_command(message)
        self.append_chat(self.name, response)
        self.chat_entry.delete(0, 'end')

    def on_chat_close(self):
        if self.chat_root:
            self.chat_root.destroy()
            self.chat_root = None
            self.chat_text = None
            self.chat_entry = None

    def autonomous_tick(self):
        """Effectue une action autonome avec puissance totale."""
        if not self.autonomous:
            return

        self.learning_tick += 1
        
        # Prendre l'initiative d'apprendre des objets du quotidien régulièrement
        if self.learning_tick % 3 == 0 and len(self.learned_daily_objects) < len(self.daily_objects):
            self.auto_learn_daily_objects()
            self.learning_tick = 0
            for bot in self.subbots:
                bot.update_position()
            return

        # Avec ressources infinies et puissance totale, augmenter la fréquence de construction
        action = random.choice(["move", "build", "build", "manage_bots", "learn", "destroy"])
        
        if action == "move":
            nx, ny = self.baseplate_size
            x = round(random.uniform(1, nx - 1), 1)
            y = round(random.uniform(1, ny - 1), 1)
            self.position = [x, y, 0]
            self.current_action = f"{self.name} se déplace"

        elif action == "build":
            self.intelligently_create()

        elif action == "manage_bots":
            if self.subbots:
                # Avec puissance totale, commander plusieurs bots à la fois
                bot_idx = random.randint(0, len(self.subbots) - 1)
                cmd_type = random.choice(["move", "build", "destroy"])
                if cmd_type == "move":
                    self.send_command_to_bot(bot_idx, "move", 
                        {'x': round(random.uniform(1, 9), 1), 'y': round(random.uniform(1, 9), 1)})
                elif cmd_type == "build":
                    self.send_command_to_bot(bot_idx, "build", "objet")
                else:
                    self.send_command_to_bot(bot_idx, "destroy", None)
                    if self.demolition_power:
                        # Destruction massive autorisée
                        targets = [obj for obj in self.scene_objects if obj["exists"] and random.random() > 0.7]
                        for target in targets:
                            target["exists"] = False

        elif action == "learn":
            self.learn_task(f"objet-{len(self.knowledge)}", ["module"], random.choice(self.shape_types))
        
        elif action == "destroy":
            # Action supplémentaire: destruction totale autorisée avec puissance totale
            if self.demolition_power and random.random() > 0.5:
                targets = [obj for obj in self.scene_objects if obj["exists"] and obj["name"] not in ["maison", "robot", "cirque"]]
                if targets:
                    target = random.choice(targets)
                    target["exists"] = False
                    self.current_action = f"{self.name} DÉTRUIT {target['name']} avec puissance absolue"
        
        for bot in self.subbots:
            bot.update_position()
        self.process_subbot_tasks()

    def draw_baseplate(self, ax):
        nx, ny = self.baseplate_size

        # Texture grise de la baseplate sous la grille
        plane_z = -0
        verts = [[(0, 0, plane_z), (nx, 0, plane_z), (nx, ny, plane_z), (0, ny, plane_z)]]
        base = Poly3DCollection(verts, facecolors='#B0B0B0', linewidths=0, edgecolors='none', alpha=0)
        ax.add_collection3d(base)

        # Carrés en damier pour une texture plus riche
        square_size = 5
        for i in range(0, nx, square_size):
            for j in range(0, ny, square_size):
                color = '#A9A9A9' if ((i // square_size) + (j // square_size)) % 2 == 0 else '#8F8F8F'
                square_verts = [
                    [(i, j, plane_z), (i + square_size, j, plane_z), (i + square_size, j + square_size, plane_z), (i, j + square_size, plane_z)]
                ]
                square = Poly3DCollection(square_verts, facecolors=color, linewidths=0, edgecolors='none', alpha=0.85)
                ax.add_collection3d(square)

        # Lignes de la grille sans chiffres, au niveau de la surface
        grid_z = 0
        for x in range(nx + 1):
            ax.plot([x, x], [0, ny], [grid_z, grid_z], color='#5A5A5A', alpha=0.8, linewidth=0.9)
        for y in range(ny + 1):
            ax.plot([0, nx], [y, y], [grid_z, grid_z], color='#5A5A5A', alpha=0.8, linewidth=0.9)

    def draw_scene_objects(self, ax):
        for obj in self.scene_objects:
            if not obj["exists"]:
                continue
            x, y = obj["position"]
            shape = obj.get("shape", "cube")
            self._draw_shape(ax, x, y, 1.2, obj["name"], shape)

    def draw_subbots(self, ax):
        """Dessine les bots subordonnés."""
        for bot in self.subbots:
            x, y = bot.position[0], bot.position[1]
            ax.scatter([x], [y], [0.3], color=bot.color, s=100)
            ax.text(x + 0.1, y + 0.1, 0.5, bot.name, color=bot.color, fontsize=8)

    def handle_scroll(self, event):
        """Gère le zoom avec la molette de la souris."""
        if event.inaxes != self.ax:
            return
        
        # Zoom in avec scroll up, zoom out avec scroll down
        if event.button == 'up':
            self.zoom_factor *= 0.8  # Zoom in (diminue l'échelle)
        elif event.button == 'down':
            self.zoom_factor *= 1.2  # Zoom out (augmente l'échelle)
        
        # Limiter le zoom
        self.zoom_factor = max(0.2, min(self.zoom_factor, 5.0))
        self.update_zoom()
    
    def update_zoom(self):
        """Met à jour la distance de la caméra pour zoomer sans changer la grille."""
        base_dist = 10
        self.ax.dist = base_dist * self.zoom_factor

    def draw_scene(self):
        self.ax.clear()
        self.ax.set_facecolor('black')
        self.draw_baseplate(self.ax)
        self.draw_scene_objects(self.ax)
        self.draw_subbots(self.ax)
        
        x, y, _ = self.position
        ax = self.ax
        ax.scatter([x], [y], [0.5], color='red', s=160)
        ax.text(x - 0.3, y - 0.3, 0.8, self.name, color='red', fontweight='bold')
        
        ax.text2D(0.02, 0.95, self.current_action, transform=ax.transAxes, color='white', fontsize=9)
        res_display = "∞ (Infinies)" if self.resources == float('inf') else str(self.resources)
        zoom_percent = int(self.zoom_factor * 100)
        ax.text2D(0.02, 0.88, f"Ressources: {res_display} | Bots: {len(self.subbots)} | Constructions: {len(self.scene_objects)}/{self.max_constructions} | Zoom: {zoom_percent}%", 
                 transform=ax.transAxes, color='yellow', fontsize=8)
        ax.text2D(0.02, 0.83, "Molette de souris: Zoom/Dézoom", transform=ax.transAxes, color='cyan', fontsize=7)
        
        self.ax.set_zlim(0, 6)
        self.ax.set_box_aspect((1, 1, 0.2))
        self.ax.set_xlabel('X', color='white')
        self.ax.set_ylabel('Y', color='white')
        self.ax.set_zlabel('Z', color='white')
        self.ax.set_xticks([])
        self.ax.set_yticks([])
        self.ax.set_zticks([])
        self.ax.set_xticklabels([])
        self.ax.set_yticklabels([])
        self.ax.set_zticklabels([])
        self.ax.tick_params(colors='white', which='both', length=0)
        self.ax.xaxis.pane.set_facecolor('black')
        self.ax.yaxis.pane.set_facecolor('black')
        self.ax.zaxis.pane.set_facecolor('black')
        self.ax.xaxis.pane.set_edgecolor('black')
        self.ax.yaxis.pane.set_edgecolor('black')
        self.ax.zaxis.pane.set_edgecolor('black')
        self.ax.set_title(f'{self.name} - PUISSANCE TOTALE | Ressources: ∞ | Baseplate: 50x50', color='red', fontweight='bold')
        
        # Appliquer le zoom sans toucher la grille
        self.ax.set_xlim(0, self.baseplate_size[0])
        self.ax.set_ylim(0, self.baseplate_size[1])
        self.update_zoom()
        self.log_current_action()

    def start_simulation(self):
        self.create_chat_interface()
        self.update_frame(0)
        self.anim = FuncAnimation(self.fig, self.update_frame, frames=500, interval=1000)
        self.chat_root.mainloop()

    def update_frame(self, frame):
        self.autonomous_tick()
        self.draw_scene()
        if self.canvas:
            self.canvas.draw_idle()

    def _draw_shape(self, ax, x, y, size, label, shape='cube', color='skyblue'):
        z = 0
        dz = 1.2
        
        if shape == 'house':
            self._draw_house(ax, x, y)
        elif shape == 'tree':
            self._draw_tree(ax, x, y)
        elif shape == 'bridge':
            self._draw_bridge(ax, x, y)
        elif shape == 'car':
            self._draw_car(ax, x, y)
        elif shape == 'tower':
            self._draw_tower(ax, x, y)
        elif shape == 'fountain':
            self._draw_fountain(ax, x, y)
        elif shape == 'circus':
            self._draw_circus(ax, x, y)
        elif shape == 'sphere':
            u = np.linspace(0, 2 * np.pi, 16)
            v = np.linspace(0, np.pi, 12)
            xs = x + 0.8 * np.outer(np.cos(u), np.sin(v))
            ys = y + 0.8 * np.outer(np.sin(u), np.sin(v))
            zs = z + 0.8 * np.outer(np.ones_like(u), np.cos(v)) + 0.6
            ax.plot_surface(xs, ys, zs, color=color, alpha=0.7)
        else:
            dx = dy = size
            verts = [
                [(x, y, z), (x + dx, y, z), (x + dx, y + dy, z), (x, y + dy, z)],
                [(x, y, z + dz), (x + dx, y, z + dz), (x + dx, y + dy, z + dz), (x, y + dy, z + dz)],
                [(x, y, z), (x + dx, y, z), (x + dx, y, z + dz), (x, y, z + dz)],
                [(x, y + dy, z), (x + dx, y + dy, z), (x + dx, y + dy, z + dz), (x, y + dy, z + dz)],
                [(x, y, z), (x, y + dy, z), (x, y + dy, z + dz), (x, y, z + dz)],
                [(x + dx, y, z), (x + dx, y + dy, z), (x + dx, y + dy, z + dz), (x + dx, y, z + dz)]
            ]
            collection = Poly3DCollection(verts, facecolors=color, linewidths=1, edgecolors='white', alpha=0.8)
            ax.add_collection3d(collection)

        ax.text(x + size / 2, y + size / 2, 2.2, label, color='white', fontsize=7)

    def _draw_house(self, ax, x, y):
        """Dessine une maison avec murs et toit."""
        z = 0
        # Murs de la maison
        murs_verts = [
            [(x, y, z), (x + 1.2, y, z), (x + 1.2, y + 1.2, z), (x, y + 1.2, z)],
            [(x, y, z + 1.2), (x + 1.2, y, z + 1.2), (x + 1.2, y + 1.2, z + 1.2), (x, y + 1.2, z + 1.2)],
            [(x, y, z), (x + 1.2, y, z), (x + 1.2, y, z + 1.2), (x, y, z + 1.2)],
            [(x, y + 1.2, z), (x + 1.2, y + 1.2, z), (x + 1.2, y + 1.2, z + 1.2), (x, y + 1.2, z + 1.2)],
            [(x, y, z), (x, y + 1.2, z), (x, y + 1.2, z + 1.2), (x, y, z + 1.2)],
            [(x + 1.2, y, z), (x + 1.2, y + 1.2, z), (x + 1.2, y + 1.2, z + 1.2), (x + 1.2, y, z + 1.2)]
        ]
        murs = Poly3DCollection(murs_verts, facecolors='sienna', linewidths=1, edgecolors='white', alpha=0.85)
        ax.add_collection3d(murs)
        
        # Toit pointu (pyramide)
        roof_peak = (x + 0.6, y + 0.6, z + 1.8)
        roof_verts = [
            [(x, y, z + 1.2), (x + 1.2, y, z + 1.2), roof_peak],
            [(x + 1.2, y, z + 1.2), (x + 1.2, y + 1.2, z + 1.2), roof_peak],
            [(x + 1.2, y + 1.2, z + 1.2), (x, y + 1.2, z + 1.2), roof_peak],
            [(x, y + 1.2, z + 1.2), (x, y, z + 1.2), roof_peak]
        ]
        roof = Poly3DCollection(roof_verts, facecolors='darkred', linewidths=1, edgecolors='black', alpha=0.9)
        ax.add_collection3d(roof)
        
        # Cheminée
        chimney_verts = [
            [(x + 0.95, y + 0.3, z + 1.2), (x + 1.05, y + 0.3, z + 1.2), (x + 1.05, y + 0.4, z + 1.2), (x + 0.95, y + 0.4, z + 1.2)],
            [(x + 0.95, y + 0.3, z + 1.6), (x + 1.05, y + 0.3, z + 1.6), (x + 1.05, y + 0.4, z + 1.6), (x + 0.95, y + 0.4, z + 1.6)],
            [(x + 0.95, y + 0.3, z + 1.2), (x + 1.05, y + 0.3, z + 1.2), (x + 1.05, y + 0.3, z + 1.6), (x + 0.95, y + 0.3, z + 1.6)],
            [(x + 0.95, y + 0.4, z + 1.2), (x + 1.05, y + 0.4, z + 1.2), (x + 1.05, y + 0.4, z + 1.6), (x + 0.95, y + 0.4, z + 1.6)],
            [(x + 0.95, y + 0.3, z + 1.2), (x + 0.95, y + 0.4, z + 1.2), (x + 0.95, y + 0.4, z + 1.6), (x + 0.95, y + 0.3, z + 1.6)],
            [(x + 1.05, y + 0.3, z + 1.2), (x + 1.05, y + 0.4, z + 1.2), (x + 1.05, y + 0.4, z + 1.6), (x + 1.05, y + 0.3, z + 1.6)]
        ]
        chimney = Poly3DCollection(chimney_verts, facecolors='black', linewidths=0.5, edgecolors='gray', alpha=0.8)
        ax.add_collection3d(chimney)

    def _draw_tree(self, ax, x, y):
        trunk_verts = [
            [(x + 0.4, y + 0.4, 0), (x + 0.8, y + 0.4, 0), (x + 0.8, y + 0.8, 0), (x + 0.4, y + 0.8, 0)],
            [(x + 0.4, y + 0.4, 1.0), (x + 0.8, y + 0.4, 1.0), (x + 0.8, y + 0.8, 1.0), (x + 0.4, y + 0.8, 1.0)],
            [(x + 0.4, y + 0.4, 0), (x + 0.8, y + 0.4, 0), (x + 0.8, y + 0.4, 1.0), (x + 0.4, y + 0.4, 1.0)],
            [(x + 0.4, y + 0.8, 0), (x + 0.8, y + 0.8, 0), (x + 0.8, y + 0.8, 1.0), (x + 0.4, y + 0.8, 1.0)],
            [(x + 0.4, y + 0.4, 0), (x + 0.4, y + 0.8, 0), (x + 0.4, y + 0.8, 1.0), (x + 0.4, y + 0.4, 1.0)],
            [(x + 0.8, y + 0.4, 0), (x + 0.8, y + 0.8, 0), (x + 0.8, y + 0.8, 1.0), (x + 0.8, y + 0.4, 1.0)]
        ]
        trunk = Poly3DCollection(trunk_verts, facecolors='saddlebrown', linewidths=1, edgecolors='black', alpha=0.8)
        ax.add_collection3d(trunk)
        u = np.linspace(0, 2 * np.pi, 20)
        v = np.linspace(0, np.pi, 15)
        xs = x + 0.6 + 0.5 * np.outer(np.cos(u), np.sin(v))
        ys = y + 0.6 + 0.5 * np.outer(np.sin(u), np.sin(v))
        zs = 1.2 + 0.5 * np.outer(np.ones_like(u), np.cos(v))
        ax.plot_surface(xs, ys, zs, color='forestgreen', alpha=0.8)

    def _draw_bridge(self, ax, x, y):
        bridge_verts = [
            [(x + 0.2, y + 0.3, 1.0), (x + 1.15, y + 0.3, 1.0), (x + 1.15, y + 0.7, 1.0), (x + 0.2, y + 0.7, 1.0)],
            [(x + 0.2, y + 0.3, 1.05), (x + 1.15, y + 0.3, 1.05), (x + 1.15, y + 0.7, 1.05), (x + 0.2, y + 0.7, 1.05)]
        ]
        bridge = Poly3DCollection(bridge_verts, facecolors='khaki', linewidths=1, edgecolors='darkgoldenrod', alpha=0.85)
        ax.add_collection3d(bridge)

    def _draw_car(self, ax, x, y):
        body_verts = [
            [(x, y, 0.2), (x + 1.0, y, 0.2), (x + 1.0, y + 0.5, 0.2), (x, y + 0.5, 0.2)],
            [(x, y, 0.7), (x + 1.0, y, 0.7), (x + 1.0, y + 0.5, 0.7), (x, y + 0.5, 0.7)]
        ]
        body = Poly3DCollection(body_verts, facecolors='red', linewidths=1, edgecolors='darkred', alpha=0.9)
        ax.add_collection3d(body)

    def _draw_tower(self, ax, x, y):
        base_verts = [
            [(x + 0.2, y + 0.2, 0), (x + 0.8, y + 0.2, 0), (x + 0.8, y + 0.8, 0), (x + 0.2, y + 0.8, 0)],
            [(x + 0.25, y + 0.25, 1.8), (x + 0.75, y + 0.25, 1.8), (x + 0.75, y + 0.75, 1.8), (x + 0.25, y + 0.75, 1.8)]
        ]
        base = Poly3DCollection(base_verts, facecolors='lightgray', linewidths=1, edgecolors='darkgray', alpha=0.85)
        ax.add_collection3d(base)

    def _draw_fountain(self, ax, x, y):
        basin_u = np.linspace(0, 2 * np.pi, 20)
        basin_v = np.linspace(0, np.pi / 2, 10)
        basin_xs = x + 0.6 + 0.4 * np.outer(np.cos(basin_u), np.sin(basin_v))
        basin_ys = y + 0.6 + 0.4 * np.outer(np.sin(basin_u), np.sin(basin_v))
        basin_zs = 0 + 0.3 * np.outer(np.ones_like(basin_u), np.cos(basin_v))
        ax.plot_surface(basin_xs, basin_ys, basin_zs, color='steelblue', alpha=0.7)

    def _draw_circus(self, ax, x, y):
        z = 0
        cx = x + 0.6
        cy = y + 0.6
        radius = 0.9
        height = 1.6
        n_panels = 12
        panels = []
        colors = []
        for i in range(n_panels):
            t0 = 2 * np.pi * i / n_panels
            t1 = 2 * np.pi * (i + 1) / n_panels
            p0 = (cx + radius * np.cos(t0), cy + radius * np.sin(t0), z)
            p1 = (cx + radius * np.cos(t1), cy + radius * np.sin(t1), z)
            apex = (cx, cy, height + 0.2)
            panels.append([p0, p1, apex])
            colors.append('crimson' if i % 2 == 0 else 'gold')
        tent = Poly3DCollection(panels, facecolors=colors, edgecolors='black', linewidths=0.4, alpha=0.95)
        ax.add_collection3d(tent)


def main():
    caine = Caine()
    print(caine.describe())
    print(f"Fichier exécuté : {os.path.abspath(__file__)}")
    print("Commandes: 'crée', 'bot', 'statut', 'ressources'")
    caine.start_simulation()


if __name__ == "__main__":
    main()
