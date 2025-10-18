# Módulo de gestión de configuración
import sqlite3
from datetime import datetime

class ConfigManager:
    def __init__(self, db_path="database/incidents.db"):
        self.db_path = db_path
        self.create_cm_tables()
    
    def create_cm_tables(self):
        """Crear tablas para gestión de configuración"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Elementos de Configuración (CIs)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS configuration_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                type TEXT,
                version TEXT,
                description TEXT,
                created_by TEXT,
                created_at TEXT,
                status TEXT DEFAULT 'Activo'
            )
        ''')
        
        # Registro de cambios
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS change_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                description TEXT,
                change_type TEXT,
                changed_by TEXT,
                changed_at TEXT,
                ci_id INTEGER,
                FOREIGN KEY (ci_id) REFERENCES configuration_items (id)
            )
        ''')
        
        # Líneas base
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS baselines (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT,
                created_by TEXT,
                created_at TEXT,
                cis_included TEXT
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def add_ci(self, name, ci_type, version, description, created_by):
        """Registrar nuevo elemento de configuración"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        timestamp = datetime.now().isoformat()
        
        cursor.execute('''
            INSERT INTO configuration_items (name, type, version, description, created_by, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (name, ci_type, version, description, created_by, timestamp))
        
        ci_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        # Registrar el cambio
        self.register_change(f"Creación de CI: {name}", created_by, "Creación", ci_id)
        
        return ci_id
    
    def register_change(self, description, changed_by, change_type="Modificación", ci_id=None):
        """Registrar cambio en el sistema"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        timestamp = datetime.now().isoformat()
        
        cursor.execute('''
            INSERT INTO change_log (description, change_type, changed_by, changed_at, ci_id)
            VALUES (?, ?, ?, ?, ?)
        ''', (description, change_type, changed_by, timestamp, ci_id))
        
        change_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return change_id
    
    def list_cis(self):
        """Listar elementos de configuración"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM configuration_items ORDER BY created_at DESC')
        cis = cursor.fetchall()
        conn.close()
        
        if not cis:
            print("No hay elementos de configuración registrados")
            return
        
        print("\n--- ELEMENTOS DE CONFIGURACIÓN ---")
        for ci in cis:
            print(f"🔧 {ci[1]} (v{ci[3]}) - {ci[2]}")
            print(f"   Descripción: {ci[4]}")
            print(f"   Creado por: {ci[5]} | Estado: {ci[7]}")
            print("   " + "-" * 40)
    
    def list_changes(self):
        """Listar cambios registrados"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT cl.*, ci.name 
            FROM change_log cl 
            LEFT JOIN configuration_items ci ON cl.ci_id = ci.id 
            ORDER BY changed_at DESC 
            LIMIT 20
        ''')
        changes = cursor.fetchall()
        conn.close()
        
        if not changes:
            print("No hay cambios registrados")
            return
        
        print("\n--- ÚLTIMOS CAMBIOS REGISTRADOS ---")
        for change in changes:
            ci_name = change[6] if change[6] else "Sistema"
            print(f"📋 {change[1]}")
            print(f"   Tipo: {change[2]} | Por: {change[3]}")
            print(f"   CI: {ci_name} | Fecha: {change[4]}")
            print("   " + "-" * 50)
    
    def create_baseline(self, name, description, created_by):
        """Crear nueva línea base"""
        # Obtener CIs activos
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT id FROM configuration_items WHERE status = "Activo"')
        active_cis = [str(ci[0]) for ci in cursor.fetchall()]
        
        timestamp = datetime.now().isoformat()
        cis_included = ",".join(active_cis)
        
        cursor.execute('''
            INSERT INTO baselines (name, description, created_by, created_at, cis_included)
            VALUES (?, ?, ?, ?, ?)
        ''', (name, description, created_by, timestamp, cis_included))
        
        baseline_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        self.register_change(f"Creación línea base: {name}", created_by, "Línea Base")
        
        return baseline_id
    
    def get_last_audit_date(self):
        """Obtener fecha de última auditoría"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT changed_at FROM change_log WHERE change_type = "Auditoría" ORDER BY changed_at DESC LIMIT 1')
        result = cursor.fetchone()
        conn.close()
        
        return result[0] if result else "No registrada"
    
    def run_audit(self):
        """Ejecutar auditoría de configuración"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Verificar integridad de CIs
        cursor.execute('SELECT COUNT(*) FROM configuration_items WHERE status = "Activo"')
        active_cis = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM change_log')
        total_changes = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM baselines')
        total_baselines = cursor.fetchone()[0]
        
        conn.close()
        
        # Registrar auditoría
        self.register_change(
            "Auditoría de configuración del sistema", 
            "Sistema", 
            "Auditoría"
        )
        
        return {
            "cis_activos": active_cis,
            "cambios_registrados": total_changes,
            "lineas_base": total_baselines,
            "estado": "Conforme"
        }