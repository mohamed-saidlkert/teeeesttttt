-- ============================================
-- SCHÉMA DE BASE DE DONNÉES - GESTION OUTILS IT
-- ============================================

-- Table principale : Outils/Équipements IT
CREATE TABLE IF NOT EXISTS tools (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100) NOT NULL,
    brand VARCHAR(50) NOT NULL,
    product_id VARCHAR(20),
    serial_number VARCHAR(9) UNIQUE NOT NULL,
    type VARCHAR(30) NOT NULL,
    localisation VARCHAR(100),
    status VARCHAR(20) DEFAULT 'AVAILABLE' CHECK(status IN ('ACTIVE', 'MAINTENANCE', 'RETIRED', 'AVAILABLE')),
    warranty_expiration DATE,
    battery_health INTEGER CHECK(battery_health >= 0 AND battery_health <= 100),
    assigned_to VARCHAR(100),
    purchase_date DATE,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Table : Catégories/Types d'équipements
CREATE TABLE IF NOT EXISTS categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(30) UNIQUE NOT NULL,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Table : Localisations
CREATE TABLE IF NOT EXISTS locations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100) UNIQUE NOT NULL,
    building VARCHAR(50),
    floor VARCHAR(20),
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Table : Historique des mouvements/modifications
CREATE TABLE IF NOT EXISTS history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tool_id INTEGER NOT NULL,
    action VARCHAR(50) NOT NULL,
    old_value TEXT,
    new_value TEXT,
    changed_by VARCHAR(100),
    changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (tool_id) REFERENCES tools(id) ON DELETE CASCADE
);

-- ============================================
-- INDEX POUR OPTIMISATION
-- ============================================

CREATE INDEX IF NOT EXISTS idx_tools_serial ON tools(serial_number);
CREATE INDEX IF NOT EXISTS idx_tools_status ON tools(status);
CREATE INDEX IF NOT EXISTS idx_tools_type ON tools(type);
CREATE INDEX IF NOT EXISTS idx_tools_assigned ON tools(assigned_to);
CREATE INDEX IF NOT EXISTS idx_history_tool ON history(tool_id);

-- ============================================
-- TRIGGERS POUR MISE À JOUR AUTOMATIQUE
-- ============================================

-- Trigger : Mise à jour du champ updated_at
CREATE TRIGGER IF NOT EXISTS update_tools_timestamp 
AFTER UPDATE ON tools
FOR EACH ROW
BEGIN
    UPDATE tools SET updated_at = CURRENT_TIMESTAMP WHERE id = NEW.id;
END;

-- Trigger : Enregistrer l'historique lors d'un changement de statut
CREATE TRIGGER IF NOT EXISTS log_status_change
AFTER UPDATE OF status ON tools
FOR EACH ROW
WHEN OLD.status != NEW.status
BEGIN
    INSERT INTO history (tool_id, action, old_value, new_value)
    VALUES (NEW.id, 'STATUS_CHANGE', OLD.status, NEW.status);
END;

-- Trigger : Enregistrer l'historique lors d'un changement d'assignation
CREATE TRIGGER IF NOT EXISTS log_assignment_change
AFTER UPDATE OF assigned_to ON tools
FOR EACH ROW
WHEN OLD.assigned_to != NEW.assigned_to OR (OLD.assigned_to IS NULL AND NEW.assigned_to IS NOT NULL) OR (OLD.assigned_to IS NOT NULL AND NEW.assigned_to IS NULL)
BEGIN
    INSERT INTO history (tool_id, action, old_value, new_value)
    VALUES (NEW.id, 'ASSIGNMENT_CHANGE', OLD.assigned_to, NEW.assigned_to);
END;

-- ============================================
-- DONNÉES INITIALES (OPTIONNEL)
-- ============================================

-- Catégories par défaut
INSERT OR IGNORE INTO categories (name, description) VALUES
    ('PC', 'Ordinateurs de bureau et portables'),
    ('Smartphone', 'Téléphones mobiles'),
    ('Imprimante', 'Imprimantes et scanners'),
    ('Serveur', 'Serveurs physiques et virtuels'),
    ('Tablette', 'Tablettes tactiles'),
    ('Accessoire', 'Claviers, souris, écrans, etc.');

-- Localisations par défaut
INSERT OR IGNORE INTO locations (name, building, floor) VALUES
    ('Stock Principal', 'Bâtiment A', 'RDC'),
    ('Bureau 101', 'Bâtiment A', '1er étage'),
    ('Salle serveurs', 'Bâtiment B', 'Sous-sol'),
    ('Atelier technique', 'Bâtiment A', 'RDC');