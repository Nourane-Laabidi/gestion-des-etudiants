import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import sqlite3
import json
import os
from datetime import datetime

# Initialisation de la base de données SQLite
def init_db():
    conn = sqlite3.connect('gestion_etudiants.db')
    cursor = conn.cursor()
    
    # Création de la table étudiants
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS etudiants (
        numero_inscription TEXT PRIMARY KEY,
        identifiant TEXT UNIQUE,
        nom TEXT,
        prenom TEXT,
        age INTEGER,
        devoir REAL,
        controle REAL,
        synthese REAL,
        moyenne REAL,
        universite TEXT,
        specialite TEXT
    )
    ''')
    
    conn.commit()
    conn.close()

# Initialiser la base de données
init_db()

class GestionEtudiantsApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Système de Gestion des Étudiants - ISET")
        self.root.geometry("1300x800")
        
        # Configuration des styles
        self.setup_styles()
        
        # Données des universités et spécialités
        self.universites = ["ISET RADES", "ISET GAFSA", "ISET TOZEUR"]
        self.specialites = [
            "GM Genie Mecanique",
            "GC Genie Civil", 
            "TI Technologies d'Informatique",
            "GE Genie Electrique"
        ]
        
        # Variables
        self.create_variables()
        
        # Interface utilisateur
        self.create_widgets()
        
        # Charger les données
        self.load_data()
        
    def setup_styles(self):
        """Configurer les styles pour l'application"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Couleurs
        self.bg_color = "#f0f0f0"
        self.primary_color = "#2c3e50"
        self.secondary_color = "#3498db"
        self.accent_color = "#e74c3c"
        
        self.root.configure(bg=self.bg_color)
        
    def create_variables(self):
        """Créer les variables Tkinter"""
        self.num_inscription_var = tk.StringVar()
        self.identifiant_var = tk.StringVar()
        self.nom_var = tk.StringVar()
        self.prenom_var = tk.StringVar()
        self.age_var = tk.IntVar()
        self.devoir_var = tk.DoubleVar()
        self.controle_var = tk.DoubleVar()
        self.synthese_var = tk.DoubleVar()
        self.moyenne_var = tk.DoubleVar()
        self.universite_var = tk.StringVar()
        self.specialite_var = tk.StringVar()
        
        # Variables pour la recherche
        self.search_var = tk.StringVar()
        self.search_criteria = tk.StringVar(value="numero_inscription")
        
    def create_widgets(self):
        """Créer tous les widgets de l'interface"""
        # Frame principal
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configurer le grid
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # Titre
        title_label = tk.Label(
            main_frame, 
            text="🎓 Système de Gestion des Étudiants - ISET", 
            font=("Arial", 18, "bold"),
            bg=self.bg_color,
            fg=self.primary_color
        )
        title_label.grid(row=0, column=0, columnspan=4, pady=(0, 20))
        
        # Formulaire de saisie
        self.create_input_form(main_frame)
        
        # Boutons d'actions
        self.create_action_buttons(main_frame)
        
        # Zone de recherche
        self.create_search_area(main_frame)
        
        # Tableau des étudiants
        self.create_students_table(main_frame)
        
        # Zone de statistiques
        self.create_statistics_area(main_frame)
        
    def create_input_form(self, parent):
        """Créer le formulaire de saisie des étudiants"""
        # Frame du formulaire
        form_frame = ttk.LabelFrame(parent, text="Informations de l'Étudiant", padding="10")
        form_frame.grid(row=1, column=0, columnspan=4, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Configurer le grid du formulaire
        for i in range(6):
            form_frame.columnconfigure(i, weight=1 if i % 2 == 1 else 0)
        
        # Numéro d'inscription (12 caractères)
        ttk.Label(form_frame, text="N° Inscription (12 caractères):").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        num_entry = ttk.Entry(form_frame, textvariable=self.num_inscription_var, width=20)
        num_entry.grid(row=0, column=1, sticky=tk.W, padx=5, pady=5)
        
        # Identifiant
        ttk.Label(form_frame, text="Identifiant:").grid(row=0, column=2, sticky=tk.W, padx=5, pady=5)
        ttk.Entry(form_frame, textvariable=self.identifiant_var, width=20).grid(row=0, column=3, sticky=tk.W, padx=5, pady=5)
        
        # Nom
        ttk.Label(form_frame, text="Nom:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        ttk.Entry(form_frame, textvariable=self.nom_var, width=20).grid(row=1, column=1, sticky=tk.W, padx=5, pady=5)
        
        # Prénom
        ttk.Label(form_frame, text="Prénom:").grid(row=1, column=2, sticky=tk.W, padx=5, pady=5)
        ttk.Entry(form_frame, textvariable=self.prenom_var, width=20).grid(row=1, column=3, sticky=tk.W, padx=5, pady=5)
        
        # Âge
        ttk.Label(form_frame, text="Âge:").grid(row=2, column=0, sticky=tk.W, padx=5, pady=5)
        ttk.Spinbox(form_frame, from_=15, to=50, textvariable=self.age_var, width=18).grid(row=2, column=1, sticky=tk.W, padx=5, pady=5)
        
        # Notes
        ttk.Label(form_frame, text="Devoir:").grid(row=2, column=2, sticky=tk.W, padx=5, pady=5)
        ttk.Spinbox(form_frame, from_=0, to=20, increment=0.5, textvariable=self.devoir_var, width=18,
                   command=self.calculate_moyenne).grid(row=2, column=3, sticky=tk.W, padx=5, pady=5)
        
        ttk.Label(form_frame, text="Contrôle:").grid(row=3, column=0, sticky=tk.W, padx=5, pady=5)
        ttk.Spinbox(form_frame, from_=0, to=20, increment=0.5, textvariable=self.controle_var, width=18,
                   command=self.calculate_moyenne).grid(row=3, column=1, sticky=tk.W, padx=5, pady=5)
        
        ttk.Label(form_frame, text="Synthèse:").grid(row=3, column=2, sticky=tk.W, padx=5, pady=5)
        ttk.Spinbox(form_frame, from_=0, to=20, increment=0.5, textvariable=self.synthese_var, width=18,
                   command=self.calculate_moyenne).grid(row=3, column=3, sticky=tk.W, padx=5, pady=5)
        
        # Moyenne (calculée automatiquement)
        ttk.Label(form_frame, text="Moyenne:").grid(row=4, column=0, sticky=tk.W, padx=5, pady=5)
        moy_label = ttk.Label(form_frame, textvariable=self.moyenne_var, font=("Arial", 10, "bold"))
        moy_label.grid(row=4, column=1, sticky=tk.W, padx=5, pady=5)
        
        # Université (liste déroulante)
        ttk.Label(form_frame, text="Université:").grid(row=4, column=2, sticky=tk.W, padx=5, pady=5)
        univ_combo = ttk.Combobox(form_frame, textvariable=self.universite_var, 
                                 values=self.universites, state="readonly", width=18)
        univ_combo.grid(row=4, column=3, sticky=tk.W, padx=5, pady=5)
        
        # Spécialité (liste déroulante)
        ttk.Label(form_frame, text="Spécialité:").grid(row=5, column=0, sticky=tk.W, padx=5, pady=5)
        spec_combo = ttk.Combobox(form_frame, textvariable=self.specialite_var, 
                                 values=self.specialites, state="readonly", width=18)
        spec_combo.grid(row=5, column=1, sticky=tk.W, padx=5, pady=5)
        
    def create_action_buttons(self, parent):
        """Créer les boutons d'actions"""
        button_frame = ttk.Frame(parent)
        button_frame.grid(row=2, column=0, columnspan=4, pady=10)
        
        # Boutons
        buttons = [
            ("➕ Ajouter", self.add_student, self.secondary_color),
            ("📝 Modifier", self.update_student, "#f39c12"),
            ("🗑️ Supprimer", self.delete_student, self.accent_color),
            ("💾 Sauvegarder", self.save_to_file, "#27ae60"),
            ("📂 Charger", self.load_from_file, "#8e44ad"),
            ("📊 Statistiques", self.show_statistics, "#16a085"),
            ("🧹 Effacer", self.clear_form, "#7f8c8d")
        ]
        
        for i, (text, command, color) in enumerate(buttons):
            btn = tk.Button(
                button_frame, 
                text=text, 
                command=command,
                bg=color,
                fg="white",
                font=("Arial", 10, "bold"),
                padx=15,
                pady=8,
                cursor="hand2"
            )
            btn.grid(row=0, column=i, padx=5)
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg="#34495e"))
            btn.bind("<Leave>", lambda e, b=btn, c=color: b.config(bg=c))
    
    def create_search_area(self, parent):
        """Créer la zone de recherche"""
        search_frame = ttk.LabelFrame(parent, text="Recherche", padding="10")
        search_frame.grid(row=3, column=0, columnspan=4, sticky=(tk.W, tk.E), pady=(0, 10))
        search_frame.columnconfigure(1, weight=1)
        
        # Critères de recherche
        ttk.Label(search_frame, text="Rechercher par:").grid(row=0, column=0, sticky=tk.W, padx=5)
        criteria_combo = ttk.Combobox(search_frame, textvariable=self.search_criteria, 
                                     values=["numero_inscription", "nom", "prenom", "specialite", "universite"],
                                     state="readonly", width=20)
        criteria_combo.grid(row=0, column=1, sticky=tk.W, padx=5)
        
        # Champ de recherche
        ttk.Label(search_frame, text="Mot-clé:").grid(row=0, column=2, sticky=tk.W, padx=5)
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=30)
        search_entry.grid(row=0, column=3, sticky=(tk.W, tk.E), padx=5)
        
        # Bouton de recherche
        search_btn = tk.Button(
            search_frame, 
            text="🔍 Rechercher", 
            command=self.search_students,
            bg=self.primary_color,
            fg="white",
            padx=15
        )
        search_btn.grid(row=0, column=4, padx=5)
        
        # Lier la touche Entrée à la recherche
        search_entry.bind("<Return>", lambda e: self.search_students())
    
    def create_students_table(self, parent):
        """Créer le tableau des étudiants"""
        table_frame = ttk.LabelFrame(parent, text="Liste des Étudiants", padding="10")
        table_frame.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 10))
        table_frame.columnconfigure(0, weight=1)
        table_frame.rowconfigure(0, weight=1)
        
        # Créer le Treeview
        columns = ("N° Inscription", "ID", "Nom", "Prénom", "Âge", "Devoir", "Contrôle", "Synthèse", "Moyenne", "Université", "Spécialité")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)
        
        # Définir les en-têtes
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100)
        
        # Barre de défilement
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        # Placement
        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # Lier la sélection
        self.tree.bind("<<TreeviewSelect>>", self.on_student_select)
        
        # Configurer le redimensionnement
        parent.rowconfigure(4, weight=1)
        parent.columnconfigure(1, weight=1)
    
    def create_statistics_area(self, parent):
        """Créer la zone de statistiques"""
        stats_frame = ttk.LabelFrame(parent, text="Statistiques", padding="10")
        stats_frame.grid(row=4, column=3, sticky=(tk.W, tk.E, tk.N, tk.S))
        stats_frame.columnconfigure(0, weight=1)
        stats_frame.rowconfigure(1, weight=1)
        
        # Boutons pour les statistiques
        stats_buttons = [
            ("📈 Répartition par Spécialité", self.show_specialite_chart),
            ("🏫 Répartition par Université", self.show_universite_chart),
            ("📊 Moyennes par Spécialité", self.show_moyenne_chart),
            ("👥 Top 5 Moyennes", self.show_top_students)
        ]
        
        for i, (text, command) in enumerate(stats_buttons):
            btn = tk.Button(
                stats_frame,
                text=text,
                command=command,
                bg="#95a5a6",
                fg="white",
                font=("Arial", 9),
                pady=5,
                width=25
            )
            btn.grid(row=i, column=0, pady=5, sticky=(tk.W, tk.E))
        
        # Canvas pour les graphiques
        self.stats_canvas = tk.Canvas(stats_frame, bg="white", width=300, height=300)
        self.stats_canvas.grid(row=4, column=0, pady=10, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Label pour les informations statistiques
        self.stats_label = tk.Label(stats_frame, text="", justify=tk.LEFT, bg="white", padx=5, pady=5)
        self.stats_label.grid(row=5, column=0, pady=5, sticky=(tk.W, tk.E))
        
        parent.rowconfigure(4, weight=1)
    
    def calculate_moyenne(self):
        """Calculer la moyenne selon la formule (devoir*1 + controle*1 + synthese*2)/4"""
        try:
            devoir = self.devoir_var.get()
            controle = self.controle_var.get()
            synthese = self.synthese_var.get()
            
            moyenne = (devoir * 1 + controle * 1 + synthese * 2) / 4
            self.moyenne_var.set(round(moyenne, 2))
        except:
            self.moyenne_var.set(0.0)
    
    def add_student(self):
        """Ajouter un nouvel étudiant"""
        # Validation des données
        if not self.validate_student_data():
            return
        
        # Vérifier le numéro d'inscription (12 caractères)
        if len(self.num_inscription_var.get()) != 12:
            messagebox.showerror("Erreur", "Le numéro d'inscription doit contenir exactement 12 caractères!")
            return
        
        try:
            conn = sqlite3.connect('gestion_etudiants.db')
            cursor = conn.cursor()
            
            # Calculer la moyenne
            self.calculate_moyenne()
            
            # Insérer l'étudiant
            cursor.execute('''
            INSERT INTO etudiants VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                self.num_inscription_var.get(),
                self.identifiant_var.get(),
                self.nom_var.get(),
                self.prenom_var.get(),
                self.age_var.get(),
                self.devoir_var.get(),
                self.controle_var.get(),
                self.synthese_var.get(),
                self.moyenne_var.get(),
                self.universite_var.get(),
                self.specialite_var.get()
            ))
            
            conn.commit()
            conn.close()
            
            messagebox.showinfo("Succès", "Étudiant ajouté avec succès!")
            self.clear_form()
            self.load_data()
            
        except sqlite3.IntegrityError:
            messagebox.showerror("Erreur", "Numéro d'inscription ou identifiant déjà existant!")
    
    def validate_student_data(self):
        """Valider les données de l'étudiant"""
        required_fields = [
            (self.num_inscription_var.get(), "Numéro d'inscription"),
            (self.identifiant_var.get(), "Identifiant"),
            (self.nom_var.get(), "Nom"),
            (self.prenom_var.get(), "Prénom"),
            (self.universite_var.get(), "Université"),
            (self.specialite_var.get(), "Spécialité")
        ]
        
        for value, field in required_fields:
            if not value:
                messagebox.showerror("Erreur", f"Le champ '{field}' est obligatoire!")
                return False
        
        # Valider l'âge
        if self.age_var.get() < 15 or self.age_var.get() > 50:
            messagebox.showerror("Erreur", "L'âge doit être entre 15 et 50 ans!")
            return False
        
        # Valider les notes
        for note_var, note_name in [(self.devoir_var, "Devoir"), 
                                    (self.controle_var, "Contrôle"), 
                                    (self.synthese_var, "Synthèse")]:
            note = note_var.get()
            if note < 0 or note > 20:
                messagebox.showerror("Erreur", f"La note {note_name} doit être entre 0 et 20!")
                return False
        
        return True
    
    def load_data(self):
        """Charger les données depuis la base de données"""
        # Effacer les données actuelles
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        try:
            conn = sqlite3.connect('gestion_etudiants.db')
            df = pd.read_sql_query("SELECT * FROM etudiants", conn)
            conn.close()
            
            # Ajouter les données au Treeview
            for _, row in df.iterrows():
                self.tree.insert("", tk.END, values=(
                    row['numero_inscription'],
                    row['identifiant'],
                    row['nom'],
                    row['prenom'],
                    row['age'],
                    row['devoir'],
                    row['controle'],
                    row['synthese'],
                    row['moyenne'],
                    row['universite'],
                    row['specialite']
                ))
            
            # Mettre à jour les statistiques
            self.update_statistics(df)
            
        except Exception as e:
            print(f"Erreur lors du chargement des données: {e}")
    
    def update_statistics(self, df):
        """Mettre à jour les informations statistiques"""
        if df.empty:
            self.stats_label.config(text="Aucun étudiant enregistré")
            return
        
        # Calculer les statistiques avec pandas
        total_etudiants = len(df)
        specialite_count = df['specialite'].value_counts()
        universite_count = df['universite'].value_counts()
        
        # Trouver la spécialité avec le plus d'étudiants
        top_specialite = specialite_count.idxmax() if not specialite_count.empty else "Aucune"
        top_specialite_count = specialite_count.max() if not specialite_count.empty else 0
        
        # Moyenne générale
        moyenne_generale = df['moyenne'].mean()
        
        # Préparer le texte des statistiques
        stats_text = f"📊 Statistiques Générales:\n"
        stats_text += f"• Total étudiants: {total_etudiants}\n"
        stats_text += f"• Moyenne générale: {moyenne_generale:.2f}/20\n"
        stats_text += f"• Spécialité la plus populaire: {top_specialite} ({top_specialite_count} étudiants)\n\n"
        
        stats_text += f"🏫 Répartition par Université:\n"
        for univ, count in universite_count.items():
            pourcentage = (count / total_etudiants) * 100
            stats_text += f"• {univ}: {count} ({pourcentage:.1f}%)\n"
        
        self.stats_label.config(text=stats_text)
    
    def on_student_select(self, event):
        """Remplir le formulaire lors de la sélection d'un étudiant"""
        selection = self.tree.selection()
        if not selection:
            return
        
        item = self.tree.item(selection[0])
        values = item['values']
        
        if values:
            self.num_inscription_var.set(values[0])
            self.identifiant_var.set(values[1])
            self.nom_var.set(values[2])
            self.prenom_var.set(values[3])
            self.age_var.set(values[4])
            self.devoir_var.set(values[5])
            self.controle_var.set(values[6])
            self.synthese_var.set(values[7])
            self.moyenne_var.set(values[8])
            self.universite_var.set(values[9])
            self.specialite_var.set(values[10])
    
    def update_student(self):
        """Mettre à jour un étudiant existant"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Avertissement", "Veuillez sélectionner un étudiant à modifier!")
            return
        
        if not self.validate_student_data():
            return
        
        try:
            conn = sqlite3.connect('gestion_etudiants.db')
            cursor = conn.cursor()
            
            # Calculer la moyenne
            self.calculate_moyenne()
            
            # Mettre à jour l'étudiant
            cursor.execute('''
            UPDATE etudiants SET
                identifiant = ?,
                nom = ?,
                prenom = ?,
                age = ?,
                devoir = ?,
                controle = ?,
                synthese = ?,
                moyenne = ?,
                universite = ?,
                specialite = ?
            WHERE numero_inscription = ?
            ''', (
                self.identifiant_var.get(),
                self.nom_var.get(),
                self.prenom_var.get(),
                self.age_var.get(),
                self.devoir_var.get(),
                self.controle_var.get(),
                self.synthese_var.get(),
                self.moyenne_var.get(),
                self.universite_var.get(),
                self.specialite_var.get(),
                self.num_inscription_var.get()
            ))
            
            conn.commit()
            conn.close()
            
            messagebox.showinfo("Succès", "Étudiant modifié avec succès!")
            self.load_data()
            
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de la modification: {e}")
    
    def delete_student(self):
        """Supprimer un étudiant"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Avertissement", "Veuillez sélectionner un étudiant à supprimer!")
            return
        
        if messagebox.askyesno("Confirmation", "Êtes-vous sûr de vouloir supprimer cet étudiant?"):
            item = self.tree.item(selection[0])
            num_inscription = item['values'][0]
            
            try:
                conn = sqlite3.connect('gestion_etudiants.db')
                cursor = conn.cursor()
                cursor.execute("DELETE FROM etudiants WHERE numero_inscription = ?", (num_inscription,))
                conn.commit()
                conn.close()
                
                messagebox.showinfo("Succès", "Étudiant supprimé avec succès!")
                self.clear_form()
                self.load_data()
                
            except Exception as e:
                messagebox.showerror("Erreur", f"Erreur lors de la suppression: {e}")
    
    def search_students(self):
        """Rechercher des étudiants"""
        search_term = self.search_var.get().strip()
        criteria = self.search_criteria.get()
        
        if not search_term:
            self.load_data()
            return
        
        try:
            conn = sqlite3.connect('gestion_etudiants.db')
            
            # Construire la requête en fonction du critère
            if criteria in ["numero_inscription", "identifiant"]:
                query = f"SELECT * FROM etudiants WHERE {criteria} = ?"
                params = (search_term,)
            else:
                query = f"SELECT * FROM etudiants WHERE {criteria} LIKE ?"
                params = (f"%{search_term}%",)
            
            df = pd.read_sql_query(query, conn, params=params)
            conn.close()
            
            # Effacer le Treeview
            for item in self.tree.get_children():
                self.tree.delete(item)
            
            # Afficher les résultats
            for _, row in df.iterrows():
                self.tree.insert("", tk.END, values=(
                    row['numero_inscription'],
                    row['identifiant'],
                    row['nom'],
                    row['prenom'],
                    row['age'],
                    row['devoir'],
                    row['controle'],
                    row['synthese'],
                    row['moyenne'],
                    row['universite'],
                    row['specialite']
                ))
            
            # Mettre à jour les statistiques pour les résultats filtrés
            self.update_statistics(df)
            
            messagebox.showinfo("Recherche", f"{len(df)} étudiant(s) trouvé(s)")
            
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de la recherche: {e}")
    
    def save_to_file(self):
        """Sauvegarder les données dans un fichier"""
        try:
            conn = sqlite3.connect('gestion_etudiants.db')
            df = pd.read_sql_query("SELECT * FROM etudiants", conn)
            conn.close()
            
            if df.empty:
                messagebox.showwarning("Avertissement", "Aucune donnée à sauvegarder!")
                return
            
            # Demander le chemin de sauvegarde
            file_path = filedialog.asksaveasfilename(
                defaultextension=".xlsx",
                filetypes=[
                    ("Fichier Excel", "*.xlsx"),
                    ("Fichier CSV", "*.csv"),
                    ("Fichier JSON", "*.json")
                ]
            )
            
            if file_path:
                if file_path.endswith('.xlsx'):
                    df.to_excel(file_path, index=False)
                elif file_path.endswith('.csv'):
                    df.to_csv(file_path, index=False)
                elif file_path.endswith('.json'):
                    df.to_json(file_path, orient='records', indent=2)
                
                messagebox.showinfo("Succès", f"Données sauvegardées dans:\n{file_path}")
                
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de la sauvegarde: {e}")
    
    def load_from_file(self):
        """Charger les données depuis un fichier"""
        try:
            file_path = filedialog.askopenfilename(
                filetypes=[
                    ("Fichier Excel", "*.xlsx"),
                    ("Fichier CSV", "*.csv"),
                    ("Fichier JSON", "*.json")
                ]
            )
            
            if not file_path:
                return
            
            # Lire le fichier
            if file_path.endswith('.xlsx'):
                df = pd.read_excel(file_path)
            elif file_path.endswith('.csv'):
                df = pd.read_csv(file_path)
            elif file_path.endswith('.json'):
                df = pd.read_json(file_path)
            else:
                messagebox.showerror("Erreur", "Format de fichier non supporté!")
                return
            
            # Vérifier les colonnes requises
            required_columns = ['numero_inscription', 'identifiant', 'nom', 'prenom', 'age', 
                              'devoir', 'controle', 'synthese', 'moyenne', 'universite', 'specialite']
            
            if not all(col in df.columns for col in required_columns):
                messagebox.showerror("Erreur", "Format de fichier incorrect!")
                return
            
            # Insérer dans la base de données
            conn = sqlite3.connect('gestion_etudiants.db')
            
            for _, row in df.iterrows():
                try:
                    conn.execute('''
                    INSERT OR REPLACE INTO etudiants VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', tuple(row[col] for col in required_columns))
                except:
                    continue
            
            conn.commit()
            conn.close()
            
            messagebox.showinfo("Succès", f"{len(df)} étudiant(s) chargé(s) avec succès!")
            self.load_data()
            
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors du chargement: {e}")
    
    def show_statistics(self):
        """Afficher les statistiques détaillées"""
        try:
            conn = sqlite3.connect('gestion_etudiants.db')
            df = pd.read_sql_query("SELECT * FROM etudiants", conn)
            conn.close()
            
            if df.empty:
                messagebox.showinfo("Statistiques", "Aucune donnée disponible!")
                return
            
            # Créer une fenêtre pour les statistiques
            stats_window = tk.Toplevel(self.root)
            stats_window.title("Statistiques Détaillées")
            stats_window.geometry("800x600")
            
            # Notebook pour les différents onglets
            notebook = ttk.Notebook(stats_window)
            
            # Onglet 1: Résumé général
            summary_frame = ttk.Frame(notebook)
            notebook.add(summary_frame, text="Résumé Général")
            
            summary_text = tk.Text(summary_frame, wrap=tk.WORD, font=("Arial", 10))
            scrollbar = ttk.Scrollbar(summary_frame, orient=tk.VERTICAL, command=summary_text.yview)
            summary_text.configure(yscrollcommand=scrollbar.set)
            
            summary_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            
            # Générer le résumé avec pandas
            summary = self.generate_summary(df)
            summary_text.insert(tk.END, summary)
            summary_text.config(state=tk.DISABLED)
            
            # Onglet 2: Tableau des moyennes
            table_frame = ttk.Frame(notebook)
            notebook.add(table_frame, text="Tableau des Moyennes")
            
            # Créer un Treeview pour les moyennes par spécialité
            tree = ttk.Treeview(table_frame, columns=("Spécialité", "Moyenne", "Étudiants", "Max", "Min"), show="headings")
            
            for col in ("Spécialité", "Moyenne", "Étudiants", "Max", "Min"):
                tree.heading(col, text=col)
                tree.column(col, width=150)
            
            # Calculer les statistiques par spécialité
            if not df.empty:
                stats_by_specialite = df.groupby('specialite').agg({
                    'moyenne': ['mean', 'count', 'max', 'min'],
                    'numero_inscription': 'first'
                }).round(2)
                
                for spec, row in stats_by_specialite.iterrows():
                    tree.insert("", tk.END, values=(
                        spec,
                        f"{row[('moyenne', 'mean')]:.2f}",
                        int(row[('moyenne', 'count')]),
                        f"{row[('moyenne', 'max')]:.2f}",
                        f"{row[('moyenne', 'min')]:.2f}"
                    ))
            
            tree.pack(fill=tk.BOTH, expand=True)
            
            notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
            
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de l'affichage des statistiques: {e}")
    
    def generate_summary(self, df):
        """Générer un résumé des données avec pandas"""
        summary = "=" * 60 + "\n"
        summary += "RAPPORT STATISTIQUE - GESTION DES ÉTUDIANTS\n"
        summary += "=" * 60 + "\n\n"
        
        summary += f"Date du rapport: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n"
        summary += f"Nombre total d'étudiants: {len(df)}\n\n"
        
        # Statistiques par université
        summary += "1. RÉPARTITION PAR UNIVERSITÉ:\n"
        summary += "-" * 40 + "\n"
        univ_stats = df['universite'].value_counts()
        for univ, count in univ_stats.items():
            percentage = (count / len(df)) * 100
            summary += f"{univ}: {count} étudiants ({percentage:.1f}%)\n"
        
        # Statistiques par spécialité
        summary += "\n2. RÉPARTITION PAR SPÉCIALITÉ:\n"
        summary += "-" * 40 + "\n"
        spec_stats = df['specialite'].value_counts()
        for spec, count in spec_stats.items():
            percentage = (count / len(df)) * 100
            summary += f"{spec}: {count} étudiants ({percentage:.1f}%)\n"
        
        # La spécialité avec le plus d'étudiants
        if not spec_stats.empty:
            top_spec = spec_stats.idxmax()
            top_count = spec_stats.max()
            summary += f"\n→ Spécialité la plus populaire: {top_spec} ({top_count} étudiants)\n"
        
        # Statistiques des notes
        summary += "\n3. STATISTIQUES DES NOTES:\n"
        summary += "-" * 40 + "\n"
        
        for col in ['devoir', 'controle', 'synthese', 'moyenne']:
            if col in df.columns:
                mean_val = df[col].mean()
                max_val = df[col].max()
                min_val = df[col].min()
                summary += f"{col.capitalize()} - Moyenne: {mean_val:.2f}, Max: {max_val:.2f}, Min: {min_val:.2f}\n"
        
        # Meilleurs étudiants
        summary += "\n4. TOP 5 DES MEILLEURS ÉTUDIANTS:\n"
        summary += "-" * 40 + "\n"
        
        top_students = df.nlargest(5, 'moyenne')[['nom', 'prenom', 'moyenne', 'specialite', 'universite']]
        for i, (_, student) in enumerate(top_students.iterrows(), 1):
            summary += f"{i}. {student['prenom']} {student['nom']} - {student['moyenne']:.2f}/20 "
            summary += f"({student['specialite']}, {student['universite']})\n"
        
        summary += "\n" + "=" * 60 + "\n"
        summary += "FIN DU RAPPORT\n"
        summary += "=" * 60
        
        return summary
    
    def show_specialite_chart(self):
        """Afficher le graphique de répartition par spécialité"""
        self.create_pie_chart('specialite', "Répartition des Étudiants par Spécialité")
    
    def show_universite_chart(self):
        """Afficher le graphique de répartition par université"""
        self.create_pie_chart('universite', "Répartition des Étudiants par Université")
    
    def show_moyenne_chart(self):
        """Afficher le graphique des moyennes par spécialité"""
        try:
            conn = sqlite3.connect('gestion_etudiants.db')
            df = pd.read_sql_query("SELECT * FROM etudiants", conn)
            conn.close()
            
            if df.empty:
                messagebox.showinfo("Information", "Aucune donnée disponible!")
                return
            
            # Calculer la moyenne par spécialité
            moyennes_par_spec = df.groupby('specialite')['moyenne'].mean().sort_values()
            
            # Créer le graphique
            fig, ax = plt.subplots(figsize=(4, 3))
            bars = ax.bar(moyennes_par_spec.index, moyennes_par_spec.values, color='skyblue')
            ax.set_title('Moyenne par Spécialité')
            ax.set_xlabel('Spécialité')
            ax.set_ylabel('Moyenne /20')
            ax.set_ylim([0, 20])
            
            # Ajouter les valeurs sur les barres
            for bar, value in zip(bars, moyennes_par_spec.values):
                ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1,
                       f'{value:.2f}', ha='center', va='bottom')
            
            plt.xticks(rotation=45, ha='right')
            plt.tight_layout()
            
            # Afficher dans le canvas
            self.display_chart_in_canvas(fig)
            
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de la création du graphique: {e}")
    
    def show_top_students(self):
        """Afficher le graphique des top étudiants"""
        try:
            conn = sqlite3.connect('gestion_etudiants.db')
            df = pd.read_sql_query("SELECT * FROM etudiants", conn)
            conn.close()
            
            if df.empty:
                messagebox.showinfo("Information", "Aucune donnée disponible!")
                return
            
            # Top 10 des meilleures moyennes
            top_10 = df.nlargest(10, 'moyenne').copy()
            top_10['nom_complet'] = top_10['prenom'] + ' ' + top_10['nom'].str[0] + '.'
            
            # Créer le graphique
            fig, ax = plt.subplots(figsize=(5, 3))
            bars = ax.barh(top_10['nom_complet'], top_10['moyenne'], color='lightgreen')
            ax.set_title('Top 10 des Meilleurs Étudiants')
            ax.set_xlabel('Moyenne /20')
            ax.set_xlim([0, 20])
            
            # Ajouter les valeurs
            for bar, value in zip(bars, top_10['moyenne']):
                ax.text(value + 0.1, bar.get_y() + bar.get_height()/2,
                       f'{value:.2f}', ha='left', va='center')
            
            plt.tight_layout()
            
            # Afficher dans le canvas
            self.display_chart_in_canvas(fig)
            
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de la création du graphique: {e}")
    
    def create_pie_chart(self, column, title):
        """Créer un diagramme circulaire"""
        try:
            conn = sqlite3.connect('gestion_etudiants.db')
            df = pd.read_sql_query("SELECT * FROM etudiants", conn)
            conn.close()
            
            if df.empty:
                messagebox.showinfo("Information", "Aucune donnée disponible!")
                return
            
            # Compter les valeurs
            counts = df[column].value_counts()
            
            # Créer le graphique
            fig, ax = plt.subplots(figsize=(4, 3))
            
            # Couleurs
            colors = plt.cm.Set3(range(len(counts)))
            
            wedges, texts, autotexts = ax.pie(counts.values, labels=counts.index, 
                                             autopct='%1.1f%%', colors=colors,
                                             startangle=90, pctdistance=0.85)
            
            ax.set_title(title)
            
            # Améliorer l'apparence
            for autotext in autotexts:
                autotext.set_color('black')
                autotext.set_fontsize(8)
                autotext.set_fontweight('bold')
            
            plt.tight_layout()
            
            # Afficher dans le canvas
            self.display_chart_in_canvas(fig)
            
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de la création du graphique: {e}")
    
    def display_chart_in_canvas(self, fig):
        """Afficher un graphique matplotlib dans le canvas"""
        # Effacer le canvas
        self.stats_canvas.delete("all")
        
        # Convertir la figure en image Tkinter
        canvas = FigureCanvasTkAgg(fig, master=self.stats_canvas)
        canvas.draw()
        
        # Obtenir l'image et l'afficher dans le canvas
        img = canvas.get_tk_widget()
        self.stats_canvas.create_window(150, 150, window=img, width=300, height=300)
    
    def clear_form(self):
        """Effacer le formulaire"""
        self.num_inscription_var.set("")
        self.identifiant_var.set("")
        self.nom_var.set("")
        self.prenom_var.set("")
        self.age_var.set(18)
        self.devoir_var.set(0.0)
        self.controle_var.set(0.0)
        self.synthese_var.set(0.0)
        self.moyenne_var.set(0.0)
        self.universite_var.set("")
        self.specialite_var.set("")
        
        # Désélectionner dans le treeview
        for item in self.tree.selection():
            self.tree.selection_remove(item)

def main():
    """Fonction principale"""
    root = tk.Tk()
    app = GestionEtudiantsApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()