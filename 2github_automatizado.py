#!/usr/bin/env python3
"""
Asistente automatizado para GitHub
- Navegación a directorios
- Git init
- Git add selectivo
- Git commit
- Crear repo con gh CLI
- Push a GitHub
"""

import os
import sys
import subprocess
import glob

def print_header(texto):
    """Imprime un encabezado bonito"""
    print("\n" + "=" * 70)
    print(f"🚀 {texto}")
    print("=" * 70)

def print_step(paso, texto):
    """Imprime un paso del proceso"""
    print(f"\n📌 PASO {paso}: {texto}")
    print("-" * 50)

def ejecutar_comando(comando, capturar_salida=False):
    """Ejecuta un comando y maneja errores"""
    try:
        if capturar_salida:
            resultado = subprocess.run(comando, shell=True, capture_output=True, text=True)
            return resultado.stdout.strip(), resultado.stderr.strip(), resultado.returncode
        else:
            resultado = subprocess.run(comando, shell=True)
            return resultado.returncode == 0
    except Exception as e:
        print(f"❌ Error ejecutando comando: {e}")
        return False if not capturar_salida else ("", str(e), 1)

def cambiar_directorio():
    """PASO 1: Cambiar al directorio deseado"""
    print_step(1, "CAMBIAR DIRECTORIO DE TRABAJO")
    
    directorio_actual = os.getcwd()
    print(f"📂 Directorio actual: {directorio_actual}")
    
    print("\n💡 Opciones:")
    print("   1. Usar directorio actual")
    print("   2. Ingresar nueva ruta")
    
    opcion = input("\n👉 Elige opción (1/2): ").strip()
    
    if opcion == "2":
        nueva_ruta = input("📝 Ingresa la ruta completa: ").strip()
        
        # Expandir ~ si es necesario
        if nueva_ruta.startswith("~"):
            nueva_ruta = os.path.expanduser(nueva_ruta)
        
        if os.path.exists(nueva_ruta):
            try:
                os.chdir(nueva_ruta)
                print(f"✅ Directorio cambiado a: {os.getcwd()}")
            except Exception as e:
                print(f"❌ Error al cambiar directorio: {e}")
                return False
        else:
            print(f"❌ La ruta '{nueva_ruta}' no existe")
            return False
    else:
        print(f"✅ Usando directorio actual: {directorio_actual}")
    
    return True

def git_init():
    """PASO 2: Inicializar repositorio git"""
    print_step(2, "INICIALIZAR REPOSITORIO GIT")
    
    # Verificar si ya es un repo git
    stdout, stderr, code = ejecutar_comando("git rev-parse --git-dir", capturar_salida=True)
    
    if code == 0:
        print("✅ Este directorio ya es un repositorio Git")
        respuesta = input("❓ ¿Reinicializar de todas formas? (s/n): ").strip().lower()
        if respuesta in ['s', 'si', 'sí', 'y', 'yes']:
            ejecutar_comando("rm -rf .git")
            print("🗑️  Repositorio anterior eliminado")
        else:
            print("✅ Manteniendo repositorio existente")
            return True
    
    # Preguntar si hacer git init
    respuesta = input("\n❓ ¿Inicializar repositorio con 'git init'? (s/n): ").strip().lower()
    
    if respuesta in ['s', 'si', 'sí', 'y', 'yes']:
        if ejecutar_comando("git init"):
            print("✅ Repositorio inicializado correctamente")
            return True
        else:
            print("❌ Error al inicializar repositorio")
            return False
    else:
        print("⏭️  Saltando git init")
        return True

def obtener_archivos_modificados():
    """Obtiene lista de archivos modificados/no trackeados"""
    # Archivos no trackeados
    stdout, _, _ = ejecutar_comando("git ls-files --others --exclude-standard", capturar_salida=True)
    no_trackeados = stdout.split('\n') if stdout else []
    
    # Archivos modificados
    stdout, _, _ = ejecutar_comando("git ls-files --modified", capturar_salida=True)
    modificados = stdout.split('\n') if stdout else []
    
    # Eliminar vacíos
    no_trackeados = [f for f in no_trackeados if f]
    modificados = [f for f in modificados if f]
    
    return no_trackeados, modificados

def git_add_selectivo():
    """PASO 3: Git add selectivo"""
    print_step(3, "GIT ADD - SELECCIONAR ARCHIVOS")
    
    # Obtener archivos modificados y no trackeados
    no_trackeados, modificados = obtener_archivos_modificados()
    todos_archivos = no_trackeados + modificados
    
    if not todos_archivos:
        print("📭 No hay archivos nuevos o modificados para agregar")
        respuesta = input("❓ ¿Agregar todos los archivos con 'git add .'? (s/n): ").strip().lower()
        if respuesta in ['s', 'si', 'sí', 'y', 'yes']:
            if ejecutar_comando("git add ."):
                print("✅ Todos los archivos agregados")
                return True
            else:
                print("❌ Error al agregar archivos")
                return False
        else:
            print("⏭️  Saltando git add")
            return True
    
    print(f"\n📊 Archivos detectados:")
    print(f"   🆕 Nuevos: {len(no_trackeados)}")
    print(f"   ✏️  Modificados: {len(modificados)}")
    
    print("\n📋 OPCIONES:")
    print("   1. git add . (todos los archivos)")
    print("   2. Seleccionar archivos individualmente")
    print("   3. Ver lista detallada y seleccionar")
    print("   4. Saltar este paso")
    
    opcion = input("\n👉 Elige opción (1-4): ").strip()
    
    if opcion == "1":
        if ejecutar_comando("git add ."):
            print("✅ Todos los archivos agregados")
            return True
        else:
            print("❌ Error al agregar archivos")
            return False
    
    elif opcion in ["2", "3"]:
        if opcion == "3":
            # Mostrar lista detallada
            print("\n📄 ARCHIVOS DETALLADOS:")
            for i, archivo in enumerate(todos_archivos, 1):
                estado = "🆕 NUEVO" if archivo in no_trackeados else "✏️  MODIFICADO"
                print(f"   {i:2d}. [{estado}] {archivo}")
        
        print("\n📝 Selecciona archivos para agregar:")
        print("   (Ejemplos: 1,3-5,7 o 'todos' para seleccionar todos)")
        seleccion = input("👉 Números: ").strip()
        
        if seleccion.lower() == 'todos':
            archivos_seleccionados = todos_archivos
        else:
            # Procesar selección tipo 1,3-5,7
            archivos_seleccionados = []
            partes = seleccion.split(',')
            
            for parte in partes:
                if '-' in parte:
                    inicio, fin = map(int, parte.split('-'))
                    for i in range(inicio, fin + 1):
                        if 1 <= i <= len(todos_archivos):
                            archivos_seleccionados.append(todos_archivos[i-1])
                else:
                    try:
                        i = int(parte)
                        if 1 <= i <= len(todos_archivos):
                            archivos_seleccionados.append(todos_archivos[i-1])
                    except:
                        pass
        
        if archivos_seleccionados:
            print(f"\n📦 Archivos seleccionados ({len(archivos_seleccionados)}):")
            for archivo in archivos_seleccionados:
                print(f"   - {archivo}")
            
            confirmar = input("\n✅ ¿Agregar estos archivos? (s/n): ").strip().lower()
            if confirmar in ['s', 'si', 'sí', 'y', 'yes']:
                # Escapar nombres de archivos con espacios
                archivos_escapados = [f'"{a}"' if ' ' in a else a for a in archivos_seleccionados]
                comando = f"git add {' '.join(archivos_escapados)}"
                
                if ejecutar_comando(comando):
                    print("✅ Archivos agregados correctamente")
                    return True
                else:
                    print("❌ Error al agregar archivos")
                    return False
            else:
                print("⏭️  Cancelado")
                return False
        else:
            print("❌ No se seleccionaron archivos válidos")
            return False
    
    else:
        print("⏭️  Saltando git add")
        return True

def git_commit():
    """PASO 4: Realizar commit"""
    print_step(4, "GIT COMMIT")
    
    # Verificar si hay cambios para commit
    stdout, _, _ = ejecutar_comando("git status --porcelain", capturar_salida=True)
    
    if not stdout:
        print("📭 No hay cambios para commit")
        respuesta = input("❓ ¿Commit vacío? (s/n): ").strip().lower()
        if respuesta not in ['s', 'si', 'sí', 'y', 'yes']:
            print("⏭️  Saltando commit")
            return True
    
    # Preguntar mensaje de commit
    print("\n📝 Ingresa el mensaje para el commit:")
    mensaje = input("👉 ").strip()
    
    if not mensaje:
        mensaje = "Actualización automática"
        print(f"📝 Usando mensaje por defecto: '{mensaje}'")
    
    # Escapar comillas en el mensaje
    mensaje = mensaje.replace('"', '\\"')
    
    comando = f'git commit -m "{mensaje}"'
    
    if ejecutar_comando(comando):
        print("✅ Commit realizado correctamente")
        return True
    else:
        print("❌ Error al hacer commit")
        return False

def crear_repo_github():
    """PASO 5: Crear repositorio en GitHub con gh CLI"""
    print_step(5, "CREAR REPOSITORIO EN GITHUB")
    
    # Verificar si gh está instalado
    stdout, stderr, code = ejecutar_comando("gh --version", capturar_salida=True)
    
    if code != 0:
        print("❌ GitHub CLI (gh) no está instalado")
        print("   Instalación: https://cli.github.com/")
        respuesta = input("❓ ¿Continuar sin crear repo? (s/n): ").strip().lower()
        return respuesta in ['s', 'si', 'sí', 'y', 'yes']
    
    # Verificar autenticación
    stdout, _, code = ejecutar_comando("gh auth status", capturar_salida=True)
    
    if code != 0:
        print("❌ No estás autenticado en GitHub CLI")
        print("   Ejecuta: gh auth login")
        respuesta = input("❓ ¿Continuar sin crear repo? (s/n): ").strip().lower()
        return respuesta in ['s', 'si', 'sí', 'y', 'yes']
    
    # Preguntar si crear repo
    respuesta = input("\n❓ ¿Crear repositorio en GitHub? (s/n): ").strip().lower()
    
    if respuesta not in ['s', 'si', 'sí', 'y', 'yes']:
        print("⏭️  Saltando creación de repositorio")
        return True
    
    # Obtener nombre del repo
    nombre_repo = input("\n📝 Nombre del repositorio: ").strip()
    
    if not nombre_repo:
        # Usar nombre del directorio actual
        nombre_repo = os.path.basename(os.getcwd())
        print(f"📝 Usando nombre del directorio: {nombre_repo}")
    
    # Preguntar visibilidad
    print("\n🌐 Visibilidad del repositorio:")
    print("   1. Público")
    print("   2. Privado")
    
    visibilidad = input("👉 Elige (1/2): ").strip()
    visibilidad_str = "--public" if visibilidad == "1" else "--private"
    
    # Crear repo
    print(f"\n🚀 Creando repositorio '{nombre_repo}'...")
    comando = f'gh repo create {nombre_repo} {visibilidad_str} --source=. --push'
    
    if ejecutar_comando(comando):
        print(f"✅ Repositorio creado: https://github.com/YOUR_USERNAME/{nombre_repo}")
        return True
    else:
        print("❌ Error al crear repositorio")
        return False

def git_push():
    """PASO 6: Push a GitHub"""
    print_step(6, "GIT PUSH")
    
    # Verificar si hay remote
    stdout, _, code = ejecutar_comando("git remote -v", capturar_salida=True)
    
    if not stdout:
        print("⚠️  No hay remote configurado")
        print("   Si creaste el repo con gh, ya debería estar configurado")
        
        respuesta = input("❓ ¿Configurar remote manualmente? (s/n): ").strip().lower()
        if respuesta in ['s', 'si', 'sí', 'y', 'yes']:
            url = input("📝 URL del repositorio (git@github.com:user/repo.git): ").strip()
            if url:
                ejecutar_comando(f"git remote add origin {url}")
                print("✅ Remote configurado")
            else:
                print("❌ URL no válida")
                return False
    
    # Cambiar a main si es necesario
    stdout, _, _ = ejecutar_comando("git branch --show-current", capturar_salida=True)
    branch_actual = stdout.strip()
    
    if branch_actual != "main":
        print(f"📌 Rama actual: {branch_actual}")
        respuesta = input("❓ ¿Cambiar a 'main'? (s/n): ").strip().lower()
        
        if respuesta in ['s', 'si', 'sí', 'y', 'yes']:
            if ejecutar_comando("git branch -M main"):
                print("✅ Rama cambiada a 'main'")
            else:
                print("❌ Error al cambiar rama")
                return False
    
    # Hacer push
    print("\n📤 Subiendo cambios a GitHub...")
    if ejecutar_comando("git push -u origin main"):
        print("✅ Push completado exitosamente")
        return True
    else:
        print("❌ Error en el push")
        return False

def main():
    """Función principal"""
    print_header("ASISTENTE AUTOMATIZADO PARA GITHUB")
    print("Este programa te guiará en todo el proceso de subir tu proyecto a GitHub\n")
    
    # Paso 1: Cambiar directorio
    if not cambiar_directorio():
        print("\n❌ No se pudo cambiar al directorio deseado")
        sys.exit(1)
    
    # Paso 2: Git init
    if not git_init():
        print("\n❌ Error en git init")
        sys.exit(1)
    
    # Paso 3: Git add selectivo
    if not git_add_selectivo():
        print("\n❌ Error en git add")
        sys.exit(1)
    
    # Paso 4: Git commit
    if not git_commit():
        print("\n❌ Error en git commit")
        sys.exit(1)
    
    # Paso 5: Crear repo en GitHub
    if not crear_repo_github():
        print("\n❌ Error creando repositorio en GitHub")
        # No salimos, quizás solo querían push a repo existente
    
    # Paso 6: Git push
    if not git_push():
        print("\n❌ Error en git push")
        sys.exit(1)
    
    print_header("¡PROCESO COMPLETADO CON ÉXITO! 🎉")
    print("\n✅ Todos los pasos se completaron correctamente")
    print("📦 Tu código está ahora en GitHub")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Programa interrumpido por el usuario")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error inesperado: {e}")
        sys.exit(1)