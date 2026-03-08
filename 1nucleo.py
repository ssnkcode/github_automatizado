#!/usr/bin/env python3
"""
LAUNCHER - Importa y ejecuta los módulos de GitHub
1. 2github_automatizado.py - Asistente para subir a GitHub
2. 3instalar_git_gh.py - Instalador de Git y GitHub CLI
"""

import os
import sys
import importlib.util

# Colores para terminal
class Colores:
    VERDE = '\033[92m'
    AMARILLO = '\033[93m'
    ROJO = '\033[91m'
    AZUL = '\033[94m'
    MAGENTA = '\033[95m'
    CIAN = '\033[96m'
    RESET = '\033[0m'
    NEGRITA = '\033[1m'

def print_color(texto, color=Colores.RESET, negrita=False):
    """Imprime texto con color"""
    if negrita:
        print(f"{Colores.NEGRITA}{color}{texto}{Colores.RESET}")
    else:
        print(f"{color}{texto}{Colores.RESET}")

def print_header(texto):
    """Imprime un encabezado bonito"""
    print_color("\n" + "=" * 70, Colores.CIAN, True)
    print_color(f"🚀 {texto}", Colores.CIAN, True)
    print_color("=" * 70, Colores.CIAN, True)

def importar_modulo(ruta_modulo, nombre_modulo):
    """Importa un módulo desde una ruta específica"""
    try:
        spec = importlib.util.spec_from_file_location(nombre_modulo, ruta_modulo)
        modulo = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(modulo)
        return modulo
    except Exception as e:
        print_color(f"❌ Error importando {ruta_modulo}: {e}", Colores.ROJO)
        return None

def preguntar_subir_github():
    """Pregunta si quiere subir proyecto a GitHub"""
    print_color("\n" + "=" * 50, Colores.MAGENTA)
    print_color("📤 ¿QUIERES SUBIR UN PROYECTO A GITHUB?", Colores.MAGENTA, True)
    print_color("=" * 50, Colores.MAGENTA)
    print_color("Esto ejecutará el asistente que te guiará paso a paso:", Colores.CIAN)
    
    respuesta = input(f"\n{Colores.NEGRITA}👉 ¿Subir proyecto a GitHub? (s/n): {Colores.RESET}").strip().lower()
    return respuesta in ['s', 'si', 'sí', 'y', 'yes']

def preguntar_instalar_git():
    """Pregunta si quiere instalar/actualizar Git y GitHub CLI"""
    print_color("\n" + "=" * 50, Colores.AZUL)
    print_color("🔧 ¿QUIERES INSTALAR O ACTUALIZAR?", Colores.AZUL, True)
    print_color("=" * 50, Colores.AZUL)
    print_color("Esto instalará/configurará Git y GitHub CLI", Colores.CIAN)
    
    respuesta = input(f"\n{Colores.NEGRITA}👉 ¿Instalar/Actualizar Git y GitHub CLI? (s/n): {Colores.RESET}").strip().lower()
    return respuesta in ['s', 'si', 'sí', 'y', 'yes']

def ejecutar_github_automatizado(modulo):
    """Ejecuta la función principal del módulo github_automatizado"""
    print_color("\n📤 EJECUTANDO ASISTENTE PARA GITHUB", Colores.MAGENTA, True)
    
    try:
        # El módulo tiene una función main()
        if hasattr(modulo, 'main'):
            modulo.main()
        else:
            # Buscar alguna función principal
            for nombre in dir(modulo):
                if nombre.startswith('main') or nombre == 'run' or nombre == 'ejecutar':
                    funcion = getattr(modulo, nombre)
                    if callable(funcion):
                        funcion()
                        break
            else:
                print_color("❌ No se encontró función principal en el módulo", Colores.ROJO)
                return False
        
        print_color("\n✅ Proceso de GitHub completado", Colores.VERDE)
        return True
        
    except Exception as e:
        print_color(f"❌ Error ejecutando github_automatizado: {e}", Colores.ROJO)
        return False

def ejecutar_instalar_git_gh(modulo):
    """Ejecuta la función principal del módulo instalar_git_gh"""
    print_color("\n🔧 EJECUTANDO INSTALADOR DE GIT Y GH CLI", Colores.AZUL, True)
    
    try:
        # El módulo tiene una función main()
        if hasattr(modulo, 'main'):
            modulo.main()
        else:
            # Buscar alguna función principal
            for nombre in dir(modulo):
                if nombre.startswith('main') or nombre == 'run' or nombre == 'instalar':
                    funcion = getattr(modulo, nombre)
                    if callable(funcion):
                        funcion()
                        break
            else:
                print_color("❌ No se encontró función principal en el módulo", Colores.ROJO)
                return False
        
        print_color("\n✅ Proceso de instalación completado", Colores.VERDE)
        return True
        
    except Exception as e:
        print_color(f"❌ Error ejecutando instalar_git_gh: {e}", Colores.ROJO)
        return False

def main():
    """Función principal del launcher"""
    try:
        print_header("LAUNCHER - IMPORTADOR DE MÓDULOS GITHUB")
        
        # Buscar los módulos
        ruta_github = "2github_automatizado.py"
        ruta_instalar = "3instalar_git_gh.py"
        
        # Verificar que existen
        if not os.path.exists(ruta_github):
            print_color(f"❌ No se encuentra: {ruta_github}", Colores.ROJO)
            print_color("   Archivos disponibles:", Colores.AMARILLO)
            for f in os.listdir("."):
                if f.endswith(".py"):
                    print_color(f"   • {f}", Colores.CIAN)
            return
        
        if not os.path.exists(ruta_instalar):
            print_color(f"❌ No se encuentra: {ruta_instalar}", Colores.ROJO)
            return
        
        # Importar los módulos
        print_color("\n📦 IMPORTANDO MÓDULOS...", Colores.CIAN, True)
        
        modulo_github = importar_modulo(ruta_github, "github_automatizado")
        modulo_instalar = importar_modulo(ruta_instalar, "instalar_git_gh")
        
        if not modulo_github or not modulo_instalar:
            print_color("\n❌ No se pudieron importar los módulos", Colores.ROJO)
            return
        
        print_color("✅ Módulos importados correctamente", Colores.VERDE)
        
        # Menú principal
        while True:
            print_header("MENÚ PRINCIPAL")
            print_color("¿Qué quieres hacer?", Colores.AMARILLO, True)
            print_color("   1️⃣  📤 SUBIR PROYECTO A GITHUB", Colores.VERDE)
            print_color("       → Ejecuta 2github_automatizado.py", Colores.VERDE)
            print_color("   2️⃣  🔧 INSTALAR/ACTUALIZAR", Colores.AZUL)
            print_color("       → Ejecuta 3instalar_git_gh.py", Colores.AZUL)
            print_color("   3️⃣  🚀 HACER TODO", Colores.MAGENTA)
            print_color("       → Instala y luego sube", Colores.MAGENTA)
            print_color("   4️⃣  ❌ SALIR", Colores.ROJO)
            
            opcion = input(f"\n{Colores.NEGRITA}👉 Elige opción (1-4): {Colores.RESET}").strip()
            
            if opcion == "1":
                if preguntar_subir_github():
                    ejecutar_github_automatizado(modulo_github)
                else:
                    print_color("\n⏭️  Operación cancelada", Colores.AMARILLO)
            
            elif opcion == "2":
                if preguntar_instalar_git():
                    ejecutar_instalar_git_gh(modulo_instalar)
                else:
                    print_color("\n⏭️  Operación cancelada", Colores.AMARILLO)
            
            elif opcion == "3":
                print_color("\n🚀 HACIENDO TODO: Instalar + Subir", Colores.MAGENTA, True)
                
                # Primero instalar
                if preguntar_instalar_git():
                    if ejecutar_instalar_git_gh(modulo_instalar):
                        print_color("\n✅ Instalación completada", Colores.VERDE)
                        
                        # Luego subir
                        if preguntar_subir_github():
                            ejecutar_github_automatizado(modulo_github)
                    else:
                        print_color("\n⚠️ Problemas con la instalación", Colores.AMARILLO)
                else:
                    print_color("\n⏭️  Instalación cancelada", Colores.AMARILLO)
            
            elif opcion == "4":
                print_color("\n👋 ¡Hasta luego!", Colores.VERDE, True)
                break
            
            else:
                print_color("\n❌ Opción no válida", Colores.ROJO)
            
            if opcion in ["1", "2", "3"]:
                input(f"\n{Colores.NEGRITA}⏎ Presiona Enter para continuar...{Colores.RESET}")
    
    except KeyboardInterrupt:
        print_color("\n\n👋 Proceso interrumpido por el usuario", Colores.AMARILLO)
        sys.exit(0)
    except Exception as e:
        print_color(f"\n❌ Error inesperado: {e}", Colores.ROJO)
        sys.exit(1)

if __name__ == "__main__":
    main()