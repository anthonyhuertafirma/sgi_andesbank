# Módulo de gestión de incidencias
import sqlite3
import csv
from datetime import datetime
import os

class IncidentManager:
    def __init__(self, db_path="database/incidents.db"):
        # Asegurar que la carpeta database existe
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self.db_path = db_path
        self.create_tables()
    
    def create_tables(self):
        """Crear tablas necesarias"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Tabla de incidencias
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS incidents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                status TEXT DEFAULT 'Abierto',
                priority TEXT DEFAULT 'Media',
                created_at TEXT,
                updated_at TEXT,
                reported_by TEXT,
                resolution_time REAL
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def add_incident(self, title, description, priority="Media", reported_by="Sistema"):
        """Agregar nueva incidencia"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        timestamp = datetime.now().isoformat()
        
        cursor.execute('''
            INSERT INTO incidents (title, description, priority, created_at, updated_at, reported_by)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (title, description, priority, timestamp, timestamp, reported_by))
        
        incident_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return incident_id
    
    def get_incidents(self):
        """Obtener todas las incidencias"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM incidents ORDER BY created_at DESC')
        incidents = cursor.fetchall()
        conn.close()
        return incidents
    
    def get_incident_by_id(self, incident_id):
        """Obtener incidencia por ID"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM incidents WHERE id = ?', (incident_id,))
        incident = cursor.fetchone()
        conn.close()
        return incident
    
    def update_incident_status(self, incident_id, new_status):
        """Actualizar estado de incidencia"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        timestamp = datetime.now().isoformat()
        
        # Calcular tiempo de resolución si se cierra
        resolution_time = None
        if new_status == "Cerrado":
            incident = self.get_incident_by_id(incident_id)
            if incident:
                created = datetime.fromisoformat(incident[5])
                resolved = datetime.now()
                resolution_time = (resolved - created).total_seconds() / 3600  # Horas
        
        cursor.execute('''
            UPDATE incidents 
            SET status = ?, updated_at = ?, resolution_time = ?
            WHERE id = ?
        ''', (new_status, timestamp, resolution_time, incident_id))
        
        conn.commit()
        conn.close()
    
    def export_to_csv(self, filename=None):
        """Exportar incidencias a CSV"""
        if not filename:
            filename = f"reports/incidents_export_{datetime.now().strftime('%Y%m%d_%H%M')}.csv"
        
        # Asegurar que la carpeta reports existe
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        
        incidents = self.get_incidents()
        
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(['ID', 'Título', 'Descripción', 'Estado', 'Prioridad', 'Creado', 'Actualizado', 'Reportado por', 'Tiempo Resolución (h)'])
            
            for incident in incidents:
                writer.writerow(incident)
        
        return filename
    
    def show_maintenance_metrics(self):
        """Mostrar métricas de mantenimiento"""
        incidents = self.get_incidents()
        
        if not incidents:
            print("No hay datos para mostrar")
            return
        
        total = len(incidents)
        open_count = len([i for i in incidents if i[3] == "Abierto"])
        in_progress = len([i for i in incidents if i[3] == "En progreso"])
        closed_count = len([i for i in incidents if i[3] == "Cerrado"])
        
        # Calcular tiempo promedio de resolución
        resolved_times = [i[8] for i in incidents if i[8] is not None]
        avg_resolution = sum(resolved_times) / len(resolved_times) if resolved_times else 0
        
        print("\n--- MÉTRICAS DE MANTENIMIENTO ---")
        print(f"• Total de incidencias: {total}")
        print(f"• Abiertas: {open_count} ({open_count/total*100:.1f}%)")
        print(f"• En progreso: {in_progress} ({in_progress/total*100:.1f}%)")
        print(f"• Cerradas: {closed_count} ({closed_count/total*100:.1f}%)")
        print(f"• Tiempo promedio de resolución: {avg_resolution:.2f} horas")
    
    def show_resolution_times(self):
        """Mostrar análisis de tiempos de resolución"""
        incidents = self.get_incidents()
        closed_incidents = [i for i in incidents if i[3] == "Cerrado" and i[8] is not None]
        
        if not closed_incidents:
            print("No hay incidencias cerradas con tiempos de resolución")
            return
        
        times = [inc[8] for inc in closed_incidents]
        
        print("\n--- TIEMPOS DE RESOLUCIÓN ---")
        print(f"• Incidencias cerradas analizadas: {len(closed_incidents)}")
        print(f"• Tiempo promedio: {sum(times)/len(times):.2f} horas")
        print(f"• Tiempo mínimo: {min(times):.2f} horas")
        print(f"• Tiempo máximo: {max(times):.2f} horas")
        
        # Análisis por prioridad
        priorities = {}
        for inc in closed_incidents:
            prio = inc[4]
            if prio not in priorities:
                priorities[prio] = []
            priorities[prio].append(inc[8])
        
        for prio, times in priorities.items():
            print(f"• {prio}: {sum(times)/len(times):.2f} horas promedio")
    
    def show_priority_report(self):
        """Mostrar reporte por prioridad"""
        incidents = self.get_incidents()
        
        priority_stats = {}
        for inc in incidents:
            prio = inc[4]
            if prio not in priority_stats:
                priority_stats[prio] = {"total": 0, "open": 0, "closed": 0}
            
            priority_stats[prio]["total"] += 1
            if inc[3] == "Abierto":
                priority_stats[prio]["open"] += 1
            elif inc[3] == "Cerrado":
                priority_stats[prio]["closed"] += 1
        
        print("\n--- REPORTE POR PRIORIDAD ---")
        for prio, stats in priority_stats.items():
            print(f"\n{prio.upper()}:")
            print(f"  Total: {stats['total']}")
            print(f"  Abiertas: {stats['open']}")
            print(f"  Cerradas: {stats['closed']}")
            closure_rate = (stats['closed'] / stats['total'] * 100) if stats['total'] > 0 else 0
            print(f"  Tasa de cierre: {closure_rate:.1f}%")
    
    def show_user_activity(self):
        """Mostrar actividad por usuario"""
        incidents = self.get_incidents()
        
        user_activity = {}
        for inc in incidents:
            user = inc[7]
            if user not in user_activity:
                user_activity[user] = 0
            user_activity[user] += 1
        
        print("\n--- ACTIVIDAD POR USUARIO ---")
        for user, count in sorted(user_activity.items(), key=lambda x: x[1], reverse=True):
            print(f"• {user}: {count} incidencias reportadas")