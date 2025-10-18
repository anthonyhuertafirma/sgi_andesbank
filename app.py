# Aplicación principal
import sqlite3
from datetime import datetime
import os
from incident_manager import IncidentManager
from config_manager import ConfigManager
from security_analyzer import SecurityAnalyzer

class SGIAndesBank:
    def __init__(self):
        self.incident_manager = IncidentManager()
        self.config_manager = ConfigManager()
        self.security_analyzer = SecurityAnalyzer()
        self.current_user = None
        
    def login(self):
        """Sistema básico de autenticación"""
        print("\n=== INICIO DE SESIÓN - SGI ANDESBANK ===")
        username = input("Usuario: ")
        password = input("Contraseña: ")
        
        # Usuarios de prueba (en producción usaría base de datos segura)
        users = {
            "admin": "admin123",
            "analista": "analista123",
            "desarrollador": "dev123"
        }
        
        if users.get(username) == password:
            self.current_user = username
            print(f"✅ Bienvenido, {username}!")
            return True
        else:
            print("❌ Credenciales incorrectas")
            return False
    
    def show_dashboard(self):
        """Panel principal del sistema"""
        print(f"\n📊 DASHBOARD - Usuario: {self.current_user}")
        print("=" * 50)
        
        # Métricas rápidas
        incidents = self.incident_manager.get_incidents()
        open_incidents = [i for i in incidents if i[3] == "Abierto"]
        high_priority = [i for i in incidents if i[4] == "Alta"]
        
        print(f"• Incidencias totales: {len(incidents)}")
        print(f"• Incidencias abiertas: {len(open_incidents)}")
        print(f"• Incidencias de alta prioridad: {len(high_priority)}")
        print(f"• Última auditoría: {self.config_manager.get_last_audit_date()}")
        
    def main_menu(self):
        """Menú principal del sistema"""
        while True:
            print("\n=== SISTEMA DE GESTIÓN DE INCIDENCIAS - ANDESBANK ===")
            print("1. 📝 Gestión de Incidencias")
            print("2. ⚙️  Gestión de Configuración")
            print("3. 🔒 Análisis de Seguridad")
            print("4. 📊 Reportes y Métricas")
            print("5. 🛡️  Auditoría del Sistema")
            print("6. 🚪 Salir")
            
            option = input("\nSeleccione una opción: ")
            
            if option == "1":
                self.incident_management_menu()
            elif option == "2":
                self.config_management_menu()
            elif option == "3":
                self.security_analysis_menu()
            elif option == "4":
                self.reports_menu()
            elif option == "5":
                self.audit_menu()
            elif option == "6":
                print("👋 ¡Hasta pronto!")
                break
            else:
                print("❌ Opción inválida")
    
    def incident_management_menu(self):
        """Menú de gestión de incidencias"""
        while True:
            print("\n--- GESTIÓN DE INCIDENCIAS ---")
            print("1. 📋 Listar todas las incidencias")
            print("2. ➕ Reportar nueva incidencia")
            print("3. ✏️  Actualizar estado de incidencia")
            print("4. 🔍 Buscar incidencia por ID")
            print("5. 📤 Exportar incidencias a CSV")
            print("6. ↩️  Volver al menú principal")
            
            option = input("\nSeleccione una opción: ")
            
            if option == "1":
                self.list_incidents()
            elif option == "2":
                self.report_incident()
            elif option == "3":
                self.update_incident_status()
            elif option == "4":
                self.search_incident()
            elif option == "5":
                self.export_incidents_csv()
            elif option == "6":
                break
            else:
                print("❌ Opción inválida")
    
    def list_incidents(self):
        """Listar todas las incidencias"""
        incidents = self.incident_manager.get_incidents()
        
        if not incidents:
            print("📭 No hay incidencias registradas")
            return
        
        print(f"\n--- LISTA DE INCIDENCIAS ({len(incidents)} totales) ---")
        for incident in incidents:
            status_icon = "🟢" if incident[3] == "Cerrado" else "🔴"
            priority_icon = "🚨" if incident[4] == "Alta" else "⚠️" if incident[4] == "Media" else "ℹ️"
            
            print(f"{status_icon} ID: {incident[0]} | {priority_icon} {incident[1]}")
            print(f"   Descripción: {incident[2]}")
            print(f"   Estado: {incident[3]} | Prioridad: {incident[4]}")
            print(f"   Creado: {incident[5]}")
            print("   " + "-" * 50)
    
    def report_incident(self):
        """Reportar nueva incidencia"""
        print("\n--- REPORTAR NUEVA INCIDENCIA ---")
        
        title = input("Título de la incidencia: ")
        description = input("Descripción detallada: ")
        
        print("\nNiveles de prioridad:")
        print("1. 🚨 Alta (Crítico - afecta operaciones)")
        print("2. ⚠️  Media (Importante - necesita solución)")
        print("3. ℹ️  Baja (Mejora o error menor)")
        
        priority_option = input("Seleccione prioridad (1-3): ")
        priority_map = {"1": "Alta", "2": "Media", "3": "Baja"}
        priority = priority_map.get(priority_option, "Media")
        
        # Registrar en CM
        change_id = self.config_manager.register_change(
            f"Reporte incidencia: {title}",
            self.current_user,
            "Incidente"
        )
        
        # Agregar incidencia
        incident_id = self.incident_manager.add_incident(
            title, description, priority, self.current_user
        )
        
        print(f"✅ Incidencia #{incident_id} reportada correctamente")
        print(f"📋 Change Request: CR-{change_id}")
    
    def update_incident_status(self):
        """Actualizar estado de una incidencia"""
        try:
            incident_id = int(input("ID de la incidencia a actualizar: "))
            incidents = self.incident_manager.get_incidents()
            incident_ids = [inc[0] for inc in incidents]
            
            if incident_id not in incident_ids:
                print("❌ ID de incidencia no válido")
                return
            
            print("\nEstados disponibles:")
            print("1. 🔴 Abierto")
            print("2. 🟡 En progreso") 
            print("3. 🟢 Cerrado")
            
            status_option = input("Seleccione nuevo estado (1-3): ")
            status_map = {"1": "Abierto", "2": "En progreso", "3": "Cerrado"}
            new_status = status_map.get(status_option, "Abierto")
            
            # Registrar cambio
            self.config_manager.register_change(
                f"Cambio estado incidencia #{incident_id} a {new_status}",
                self.current_user,
                "Cambio Estado"
            )
            
            self.incident_manager.update_incident_status(incident_id, new_status)
            print(f"✅ Estado de incidencia #{incident_id} actualizado a '{new_status}'")
            
        except ValueError:
            print("❌ ID debe ser un número")
    
    def search_incident(self):
        """Buscar incidencia por ID"""
        try:
            incident_id = int(input("ID de la incidencia a buscar: "))
            incident = self.incident_manager.get_incident_by_id(incident_id)
            
            if incident:
                print(f"\n--- DETALLES INCIDENCIA #{incident_id} ---")
                print(f"Título: {incident[1]}")
                print(f"Descripción: {incident[2]}")
                print(f"Estado: {incident[3]}")
                print(f"Prioridad: {incident[4]}")
                print(f"Reportado por: {incident[7]}")
                print(f"Creado: {incident[5]}")
                print(f"Actualizado: {incident[6]}")
            else:
                print("❌ Incidencia no encontrada")
                
        except ValueError:
            print("❌ ID debe ser un número")
    
    def export_incidents_csv(self):
        """Exportar incidencias a CSV"""
        filename = self.incident_manager.export_to_csv()
        print(f"✅ Incidencias exportadas a: {filename}")
    
    def config_management_menu(self):
        """Menú de gestión de configuración"""
        while True:
            print("\n--- GESTIÓN DE CONFIGURACIÓN ---")
            print("1. 📋 Listar elementos de configuración")
            print("2. ➕ Registrar nuevo CI")
            print("3. 📝 Listar cambios registrados")
            print("4. 🏷️  Crear línea base")
            print("5. ↩️  Volver al menú principal")
            
            option = input("\nSeleccione una opción: ")
            
            if option == "1":
                self.config_manager.list_cis()
            elif option == "2":
                self.register_new_ci()
            elif option == "3":
                self.config_manager.list_changes()
            elif option == "4":
                self.create_baseline()
            elif option == "5":
                break
            else:
                print("❌ Opción inválida")
    
    def register_new_ci(self):
        """Registrar nuevo elemento de configuración"""
        print("\n--- REGISTRAR NUEVO ELEMENTO DE CONFIGURACIÓN ---")
        
        name = input("Nombre del CI: ")
        ci_type = input("Tipo (Código/Documento/BD/Config): ")
        version = input("Versión: ")
        description = input("Descripción: ")
        
        self.config_manager.add_ci(name, ci_type, version, description, self.current_user)
        print("✅ Elemento de configuración registrado correctamente")
    
    def create_baseline(self):
        """Crear nueva línea base"""
        print("\n--- CREAR LÍNEA BASE ---")
        name = input("Nombre de la línea base: ")
        description = input("Descripción: ")
        
        baseline_id = self.config_manager.create_baseline(name, description, self.current_user)
        print(f"✅ Línea base '{name}' creada correctamente (ID: {baseline_id})")
    
    def security_analysis_menu(self):
        """Menú de análisis de seguridad"""
        while True:
            print("\n--- ANÁLISIS DE SEGURIDAD ---")
            print("1. 🔍 Analizar código con SAST")
            print("2. 📊 Ver reportes de seguridad")
            print("3. ⚡ Ejecutar análisis rápido")
            print("4. ↩️  Volver al menú principal")
            
            option = input("\nSeleccione una opción: ")
            
            if option == "1":
                self.run_sast_analysis()
            elif option == "2":
                self.security_analyzer.show_security_reports()
            elif option == "3":
                self.security_analyzer.quick_scan()
            elif option == "4":
                break
            else:
                print("❌ Opción inválida")
    
    def run_sast_analysis(self):
        """Ejecutar análisis SAST"""
        print("\n--- ANÁLISIS SAST ---")
        file_path = input("Ruta del archivo a analizar (o Enter para ejemplo): ")
        
        if not file_path:
            # Crear archivo de ejemplo con posibles vulnerabilidades
            file_path = "ejemplo_vulnerable.py"
            with open(file_path, "w") as f:
                f.write('''# Ejemplo de código con posibles vulnerabilidades
import sqlite3

def login(username, password):
    query = f"SELECT * FROM users WHERE username = '{username}' AND password = '{password}'"
    conn = sqlite3.connect('test.db')
    cursor = conn.cursor()
    cursor.execute(query)  # Posible SQL injection
    return cursor.fetchone()

def get_user_data(user_id):
    import os
    os.system(f"echo {user_id}")  # Posible command injection
    eval("print('hello')")  # Uso de eval
''')
            print(f"📄 Archivo de ejemplo creado: {file_path}")
        
        results = self.security_analyzer.analyze_file(file_path)
        print(f"\n🔎 Resultados del análisis SAST para {file_path}:")
        for issue in results:
            print(f"   {issue}")
    
    def reports_menu(self):
        """Menú de reportes y métricas"""
        while True:
            print("\n--- REPORTES Y MÉTRICAS ---")
            print("1. 📈 Métricas de mantenimiento")
            print("2. ⏱️  Tiempos de resolución")
            print("3. 🐛 Reporte de bugs por prioridad")
            print("4. 👤 Actividad por usuario")
            print("5. ↩️  Volver al menú principal")
            
            option = input("\nSeleccione una opción: ")
            
            if option == "1":
                self.incident_manager.show_maintenance_metrics()
            elif option == "2":
                self.incident_manager.show_resolution_times()
            elif option == "3":
                self.incident_manager.show_priority_report()
            elif option == "4":
                self.incident_manager.show_user_activity()
            elif option == "5":
                break
            else:
                print("❌ Opción inválida")
    
    def audit_menu(self):
        """Menú de auditoría"""
        print("\n--- AUDITORÍA DEL SISTEMA ---")
        print("🔍 Ejecutando auditoría de configuración...")
        
        audit_results = self.config_manager.run_audit()
        print("✅ Auditoría completada")
        print(f"📋 Resultados: {audit_results}")

def main():
    """Función principal"""
    system = SGIAndesBank()
    
    # Login
    if not system.login():
        return
    
    # Mostrar dashboard
    system.show_dashboard()
    
    # Ejecutar menú principal
    system.main_menu()

if __name__ == "__main__":
    main()