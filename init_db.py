"""
init_db.py
Script d'initialisation de la base de données SQLite
Crée les tables et charge les données initiales depuis schema.sql
"""

import sqlite3
import os
from pathlib import Path


class DatabaseInitializer:
    """Classe pour initialiser la base de données"""
    
    def __init__(self, db_path: str = None, schema_path: str = None):
        """
        Initialise le gestionnaire de base de données
        
        Args:
            db_path: Chemin vers le fichier de base de données
            schema_path: Chemin vers le fichier schema.sql
        """
        # Déterminer le chemin du dossier database
        current_dir = Path(__file__).parent
        
        # Chemin de la base de données
        self.db_path = db_path or os.path.join(current_dir, 'database.db')
        
        # Chemin du schéma SQL
        self.schema_path = schema_path or os.path.join(current_dir, 'schema.sql')
        
    def database_exists(self) -> bool:
        """Vérifie si la base de données existe déjà"""
        return os.path.exists(self.db_path)
    
    def create_database(self, force: bool = False) -> bool:
        """
        Crée la base de données en exécutant le fichier schema.sql
        
        Args:
            force: Si True, supprime et recrée la base même si elle existe
            
        Returns:
            bool: True si la création a réussi, False sinon
        """
        try:
            # Vérifier si la base existe déjà
            if self.database_exists() and not force:
                print(f"⚠️  La base de données existe déjà : {self.db_path}")
                response = input("Voulez-vous la recréer ? (o/N) : ").strip().lower()
                if response != 'o':
                    print("❌ Opération annulée.")
                    return False
                
            # Supprimer l'ancienne base si force=True ou si l'utilisateur a confirmé
            if self.database_exists():
                os.remove(self.db_path)
                print(f"🗑️  Ancienne base supprimée : {self.db_path}")
            
            # Vérifier que le fichier schema.sql existe
            if not os.path.exists(self.schema_path):
                print(f"❌ Fichier schema.sql introuvable : {self.schema_path}")
                return False
            
            # Lire le contenu du fichier schema.sql
            with open(self.schema_path, 'r', encoding='utf-8') as f:
                schema_sql = f.read()
            
            # Créer la connexion et exécuter le schéma
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Exécuter le script SQL
            cursor.executescript(schema_sql)
            
            # Valider les changements
            conn.commit()
            
            # Vérifier les tables créées
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
            tables = cursor.fetchall()
            
            print(f"✅ Base de données créée avec succès : {self.db_path}")
            print(f"📊 Tables créées : {len(tables)}")
            for table in tables:
                print(f"   - {table[0]}")
            
            conn.close()
            return True
            
        except sqlite3.Error as e:
            print(f"❌ Erreur SQLite : {e}")
            return False
        except Exception as e:
            print(f"❌ Erreur inattendue : {e}")
            return False
    
    def check_database_integrity(self) -> bool:
        """
        Vérifie l'intégrité de la base de données
        
        Returns:
            bool: True si la base est valide, False sinon
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Vérifier l'intégrité
            cursor.execute("PRAGMA integrity_check;")
            result = cursor.fetchone()
            
            conn.close()
            
            if result[0] == 'ok':
                print("✅ Intégrité de la base de données : OK")
                return True
            else:
                print(f"❌ Problème d'intégrité : {result[0]}")
                return False
                
        except sqlite3.Error as e:
            print(f"❌ Erreur lors de la vérification : {e}")
            return False
    
    def get_statistics(self) -> dict:
        """
        Récupère des statistiques sur la base de données
        
        Returns:
            dict: Dictionnaire avec les statistiques
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            stats = {}
            
            # Compter les outils
            cursor.execute("SELECT COUNT(*) FROM tools;")
            stats['tools'] = cursor.fetchone()[0]
            
            # Compter les catégories
            cursor.execute("SELECT COUNT(*) FROM categories;")
            stats['categories'] = cursor.fetchone()[0]
            
            # Compter les localisations
            cursor.execute("SELECT COUNT(*) FROM locations;")
            stats['locations'] = cursor.fetchone()[0]
            
            # Compter les entrées d'historique
            cursor.execute("SELECT COUNT(*) FROM history;")
            stats['history_entries'] = cursor.fetchone()[0]
            
            conn.close()
            
            return stats
            
        except sqlite3.Error as e:
            print(f"❌ Erreur lors de la récupération des statistiques : {e}")
            return {}


def main():
    """Fonction principale pour exécuter le script"""
    print("=" * 50)
    print("🚀 INITIALISATION DE LA BASE DE DONNÉES")
    print("=" * 50)
    print()
    
    # Créer l'initialiseur
    db_init = DatabaseInitializer()
    
    # Créer la base de données
    success = db_init.create_database()
    
    if success:
        print()
        print("=" * 50)
        print("📈 STATISTIQUES")
        print("=" * 50)
        
        # Vérifier l'intégrité
        db_init.check_database_integrity()
        
        # Afficher les statistiques
        stats = db_init.get_statistics()
        if stats:
            print(f"\n📊 Contenu de la base :")
            print(f"   - Outils : {stats.get('tools', 0)}")
            print(f"   - Catégories : {stats.get('categories', 0)}")
            print(f"   - Localisations : {stats.get('locations', 0)}")
            print(f"   - Entrées historique : {stats.get('history_entries', 0)}")
        
        print()
        print("✅ Initialisation terminée avec succès !")
    else:
        print()
        print("❌ L'initialisation a échoué.")
    
    print("=" * 50)


if __name__ == "__main__":
    main()