#!/usr/bin/env python3
"""
Asistente automatizado para GitHub
Con verificación y configuración de identidad Git
"""

import os
import sys
import subprocess
import platform
import getpass
import re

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

def print_step(numero, texto):
    """Imprime un paso del proceso"""
    print_color(f"\n📌 {numero}: {texto}", Colores.AMARILLO, True)
    print_color("-" * 50, Colores.AMARILLO)

def ejecutar_comando(comando, capturar_salida=False, shell=True, mostrar_error=True):
    """Ejecuta un comando y maneja errores"""
    try:
        if capturar_salida:
            resultado = subprocess.run(comando, shell=shell, capture_output=True, text=True)
            return resultado.stdout.strip(), resultado.stderr.strip(), resultado.returncode
        else:
            print_color(f"⚙️  Ejecutando: {comando}", Colores.AZUL)
            resultado = subprocess.run(comando, shell=shell)
            if resultado.returncode == 0:
                print_color("✅ Comando ejecutado correctamente", Colores.VERDE)
            else:
                if mostrar_error:
                    print_color(f"❌ Error ejecutando comando (código: {resultado.returncode})", Colores.ROJO)
            return resultado.returncode == 0
    except Exception as e:
        if mostrar_error:
            print_color(f"❌ Error ejecutando comando: {e}", Colores.ROJO)
        return False if not capturar_salida else ("", str(e), 1)

def verificar_git_instalado():
    """Verifica si Git está instalado"""
    print_color("\n🔍 Verificando instalación de Git...", Colores.AZUL)
    
    stdout, stderr, code = ejecutar_comando("git --version", capturar_salida=True, mostrar_error=False)
    if code == 0 and stdout:
        print_color(f"✅ Git instalado: {stdout}", Colores.VERDE)
        return True
    else:
        print_color("❌ Git no está instalado", Colores.ROJO)
        return False

def configurar_identidad_git():
    """Configura la identidad de usuario en Git"""
    print_color("\n🔧 Verificando configuración de identidad Git...", Colores.AZUL)
    
    # Verificar si ya está configurado
    nombre_actual, _, _ = ejecutar_comando("git config --global user.name", capturar_salida=True, mostrar_error=False)
    email_actual, _, _ = ejecutar_comando("git config --global user.email", capturar_salida=True, mostrar_error=False)
    
    if nombre_actual and email_actual:
        print_color(f"✅ Identidad ya configurada:", Colores.VERDE)
        print_color(f"   Nombre: {nombre_actual}", Colores.VERDE)
        print_color(f"   Email: {email_actual}", Colores.VERDE)
        return True
    
    print_color("\n⚠️  Identidad de Git no configurada", Colores.AMARILLO)
    print_color("   Es necesario configurar tu nombre y email para hacer commits", Colores.AMARILLO)
    
    # Obtener información del sistema para sugerencias
    sistema_usuario = getpass.getuser()
    nombre_host = platform.node()
    
    sugerencia_email = f"{sistema_usuario}@{nombre_host}"
    
    print_color("\n📝 CONFIGURACIÓN DE IDENTIDAD GIT", Colores.CIAN, True)
    print_color("\n💡 Sugerencias:", Colores.AZUL)
    print_color(f"   • Email sugerido: {sugerencia_email}", Colores.AZUL)
    print_color(f"   • Nombre sugerido: {sistema_usuario}", Colores.AZUL)
    print_color(f"   • (o usa tu email de GitHub)", Colores.AZUL)
    
    print_color("\n" + "-" * 50, Colores.AMARILLO)
    
    # Solicitar configuración
    while True:
        nombre = input(f"{Colores.NEGRITA}{Colores.CIAN}👤 Ingresa tu nombre para Git{Colores.RESET}: ").strip()
        if nombre:
            break
        print_color("❌ El nombre no puede estar vacío", Colores.ROJO)
    
    while True:
        email = input(f"{Colores.NEGRITA}{Colores.CIAN}📧 Ingresa tu email para Git{Colores.RESET}: ").strip()
        if email and '@' in email and '.' in email:
            break
        elif not email:
            print_color("❌ El email no puede estar vacío", Colores.ROJO)
        else:
            print_color("❌ El email debe tener formato válido (usuario@dominio.com)", Colores.ROJO)
    
    # Configurar globalmente
    print_color("\n⚙️  Configurando identidad global...", Colores.AZUL)
    
    exito_nombre = ejecutar_comando(f'git config --global user.name "{nombre}"', mostrar_error=False)
    exito_email = ejecutar_comando(f'git config --global user.email "{email}"', mostrar_error=False)
    
    if exito_nombre and exito_email:
        print_color("✅ Identidad configurada correctamente", Colores.VERDE)
        print_color(f"   Nombre: {nombre}", Colores.VERDE)
        print_color(f"   Email: {email}", Colores.VERDE)
        return True
    else:
        print_color("❌ Error configurando identidad", Colores.ROJO)
        return False

def verificar_y_configurar_git():
    """Verifica instalación y configuración de Git"""
    if not verificar_git_instalado():
        print_color("\n❌ Git no está instalado. Por favor, instálalo primero:", Colores.ROJO, True)
        print_color("   • En Kali/Debian/Ubuntu: sudo apt install git", Colores.AZUL)
        print_color("   • En Windows: Descargar de https://git-scm.com/", Colores.AZUL)
        
        respuesta = input(f"\n{Colores.NEGRITA}¿Quieres intentar instalar Git automáticamente? (s/n): {Colores.RESET}").strip().lower()
        if respuesta in ['s', 'si', 'sí', 'y', 'yes']:
            return instalar_git_auto()
        return False
    
    return configurar_identidad_git()

def instalar_git_auto():
    """Intenta instalar Git automáticamente según el sistema"""
    sistema = platform.system()
    
    if sistema == "Linux":
        print_color("\n📦 Instalando Git con apt...", Colores.AZUL)
        return ejecutar_comando("sudo apt update && sudo apt install -y git")
    elif sistema == "Windows":
        print_color("\n⚠️  En Windows necesitas instalar Git manualmente desde:", Colores.AMARILLO)
        print_color("   https://git-scm.com/download/win", Colores.AZUL)
        return False
    else:
        print_color("❌ Sistema no soportado para instalación automática", Colores.ROJO)
        return False

def cambiar_directorio():
    """Cambia el directorio de trabajo"""
    print_step("1️⃣", "CAMBIAR DIRECTORIO DE TRABAJO")
    
    directorio_actual = os.getcwd()
    print_color(f"📂 Directorio actual: {directorio_actual}", Colores.CIAN)
    
    print_color("\n💡 Opciones:", Colores.AMARILLO)
    print_color("   1. Usar directorio actual", Colores.VERDE)
    print_color("   2. Ingresar nueva ruta", Colores.AZUL)
    
    opcion = input(f"\n{Colores.NEGRITA}👉 Elige opción (1/2): {Colores.RESET}").strip()
    
    if opcion == "2":
        while True:
            nueva_ruta = input(f"{Colores.NEGRITA}📝 Ingresa la ruta completa: {Colores.RESET}").strip()
            if os.path.exists(nueva_ruta):
                os.chdir(nueva_ruta)
                print_color(f"✅ Directorio cambiado a: {os.getcwd()}", Colores.VERDE)
                break
            else:
                print_color("❌ La ruta no existe", Colores.ROJO)
                if input("¿Intentar otra ruta? (s/n): ").strip().lower() not in ['s', 'si', 'sí', 'y', 'yes']:
                    break
    else:
        print_color(f"✅ Usando directorio actual: {directorio_actual}", Colores.VERDE)
    
    return True

def inicializar_git():
    """Inicializa repositorio Git si no existe"""
    print_step("2️⃣", "INICIALIZAR REPOSITORIO GIT")
    
    # Verificar si ya es un repositorio Git
    if os.path.exists(".git"):
        print_color("✅ Ya existe un repositorio Git en este directorio", Colores.VERDE)
        return True
    
    respuesta = input(f"\n{Colores.NEGRITA}❓ ¿Inicializar repositorio con 'git init'? (s/n): {Colores.RESET}").strip().lower()
    
    if respuesta in ['s', 'si', 'sí', 'y', 'yes']:
        if ejecutar_comando("git init"):
            print_color("✅ Repositorio inicializado correctamente", Colores.VERDE)
            return True
        else:
            print_color("❌ Error al inicializar repositorio", Colores.ROJO)
            return False
    else:
        print_color("⏭️  Saltando inicialización de Git", Colores.AMARILLO)
        return True

def git_add():
    """Añade archivos al área de staging"""
    print_step("3️⃣", "GIT ADD - SELECCIONAR ARCHIVOS")
    
    # Obtener estado de Git
    stdout, stderr, code = ejecutar_comando("git status --porcelain", capturar_salida=True)
    
    if code != 0:
        print_color("❌ Error al obtener estado de Git", Colores.ROJO)
        return False
    
    if not stdout:
        print_color("📊 No hay archivos para agregar (todo está commiteado)", Colores.AMARILLO)
        return True
    
    # Contar archivos nuevos y modificados
    lineas = stdout.strip().split('\n')
    nuevos = sum(1 for linea in lineas if linea.startswith('??'))
    modificados = sum(1 for linea in lineas if linea.startswith(' M') or linea.startswith('M '))
    
    print_color(f"\n📊 Archivos detectados:", Colores.CIAN)
    print_color(f"   🆕 Nuevos: {nuevos}", Colores.VERDE if nuevos > 0 else Colores.RESET)
    print_color(f"   ✏️  Modificados: {modificados}", Colores.AMARILLO if modificados > 0 else Colores.RESET)
    
    print_color("\n📋 OPCIONES:", Colores.AMARILLO)
    print_color("   1. git add . (todos los archivos)", Colores.VERDE)
    print_color("   2. Seleccionar archivos individualmente", Colores.AZUL)
    print_color("   3. Ver lista detallada y seleccionar", Colores.MAGENTA)
    print_color("   4. Saltar este paso", Colores.AMARILLO)
    
    opcion = input(f"\n{Colores.NEGRITA}👉 Elige opción (1-4): {Colores.RESET}").strip()
    
    if opcion == "1":
        return ejecutar_comando("git add .")
    
    elif opcion == "2" or opcion == "3":
        if opcion == "3":
            print_color("\n📋 Lista detallada de archivos:", Colores.CIAN)
            for linea in lineas:
                if linea.strip():
                    estado = linea[:2]
                    archivo = linea[3:]
                    if estado == '??':
                        print_color(f"   🆕 {archivo}", Colores.VERDE)
                    elif 'M' in estado:
                        print_color(f"   ✏️  {archivo}", Colores.AMARILLO)
                    else:
                        print(f"   {estado} {archivo}")
        
        # Selección individual
        archivos_para_add = []
        print_color("\n📝 Selecciona archivos para agregar (escribe 'fin' para terminar):", Colores.CIAN)
        
        archivos_lista = [linea[3:] for linea in lineas if linea.strip()]
        for i, archivo in enumerate(archivos_lista, 1):
            print_color(f"   {i}. {archivo}", Colores.AZUL)
        
        while True:
            seleccion = input(f"{Colores.NEGRITA}  Número o nombre del archivo (o 'fin'): {Colores.RESET}").strip()
            if seleccion.lower() == 'fin':
                break
            elif seleccion.isdigit() and 1 <= int(seleccion) <= len(archivos_lista):
                archivo = archivos_lista[int(seleccion)-1]
                if archivo not in archivos_para_add:
                    archivos_para_add.append(archivo)
                    print_color(f"  ✅ Añadido: {archivo}", Colores.VERDE)
            elif seleccion in archivos_lista:
                if seleccion not in archivos_para_add:
                    archivos_para_add.append(seleccion)
                    print_color(f"  ✅ Añadido: {seleccion}", Colores.VERDE)
            else:
                print_color("  ❌ Selección no válida", Colores.ROJO)
        
        if archivos_para_add:
            return ejecutar_comando(f"git add {' '.join(f'\"{a}\"' for a in archivos_para_add)}")
        else:
            print_color("⏭️  No se seleccionaron archivos", Colores.AMARILLO)
            return True
    
    else:
        print_color("⏭️  Saltando paso de git add", Colores.AMARILLO)
        return True

def git_commit():
    """Realiza commit de los cambios"""
    print_step("4️⃣", "GIT COMMIT")
    
    # Verificar si hay cambios para commitear
    stdout, stderr, code = ejecutar_comando("git diff --cached --quiet", capturar_salida=True, mostrar_error=False)
    
    if code == 0:  # No hay cambios en staging
        print_color("📊 No hay cambios para commitear", Colores.AMARILLO)
        return True
    
    mensaje = input(f"\n{Colores.NEGRITA}📝 Ingresa el mensaje para el commit:{Colores.RESET}\n👉 ")
    
    if not mensaje:
        mensaje = "Actualización automática"
        print_color(f"📝 Usando mensaje por defecto: '{mensaje}'", Colores.AMARILLO)
    
    # Escapar comillas en el mensaje
    mensaje = mensaje.replace('"', '\\"')
    
    if ejecutar_comando(f'git commit -m "{mensaje}"'):
        print_color("✅ Commit realizado correctamente", Colores.VERDE)
        return True
    else:
        print_color("❌ Error al hacer commit", Colores.ROJO)
        return False

def verificar_github_cli():
    """Verifica si GitHub CLI está instalado y configurado"""
    print_color("\n🔍 Verificando GitHub CLI...", Colores.AZUL)
    
    stdout, stderr, code = ejecutar_comando("gh --version", capturar_salida=True, mostrar_error=False)
    if code != 0 or not stdout:
        print_color("❌ GitHub CLI no está instalado", Colores.ROJO)
        print_color("\n📦 Para instalar:", Colores.AZUL)
        print_color("   • En Kali/Debian/Ubuntu:", Colores.VERDE)
        print_color("     curl -fsSL https://cli.github.com/packages/githubcli-archive-keyring.gpg | sudo dd of=/usr/share/keyrings/githubcli-archive-keyring.gpg", Colores.VERDE)
        print_color("     sudo chmod go+r /usr/share/keyrings/githubcli-archive-keyring.gpg", Colores.VERDE)
        print_color('     echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/githubcli-archive-keyring.gpg] https://cli.github.com/packages stable main" | sudo tee /etc/apt/sources.list.d/github-cli.list > /dev/null', Colores.VERDE)
        print_color("     sudo apt update", Colores.VERDE)
        print_color("     sudo apt install gh", Colores.VERDE)
        print_color("\n   • En Windows: winget install --id GitHub.cli", Colores.VERDE)
        return False
    
    # Verificar autenticación
    stdout, stderr, code = ejecutar_comando("gh auth status", capturar_salida=True, mostrar_error=False)
    if code != 0:
        print_color("⚠️  GitHub CLI instalado pero no autenticado", Colores.AMARILLO)
        respuesta = input(f"\n{Colores.NEGRITA}¿Quieres autenticarte ahora? (s/n): {Colores.RESET}").strip().lower()
        if respuesta in ['s', 'si', 'sí', 'y', 'yes']:
            print_color("\n⚙️  Ejecutando 'gh auth login'...", Colores.AZUL)
            print_color("   Sigue las instrucciones en el navegador", Colores.AZUL)
            ejecutar_comando("gh auth login", mostrar_error=True)
        return False
    
    print_color("✅ GitHub CLI instalado y autenticado", Colores.VERDE)
    return True

def manejar_repositorio_existente():
    """Maneja la situación cuando ya existe un repositorio en GitHub"""
    print_step("🔄", "REPOSITORIO EXISTENTE DETECTADO")
    
    print_color("\n⚠️  Ya existe un repositorio con ese nombre en tu cuenta de GitHub", Colores.AMARILLO, True)
    print_color("\n¿Qué quieres hacer?", Colores.CIAN, True)
    print_color("   1️⃣  🔄 SOLUCIÓN RÁPIDA: Conectar y forzar push (sobrescribe en GitHub)", Colores.VERDE)
    print_color("   2️⃣  🗑️  ELIMINAR: Borrar el repositorio existente y crear uno nuevo", Colores.ROJO)
    print_color("   3️⃣  ⏭️  CANCELAR: No hacer nada con GitHub", Colores.AMARILLO)
    
    opcion = input(f"\n{Colores.NEGRITA}👉 Elige opción (1-3): {Colores.RESET}").strip()
    
    if opcion == "1":
        return conectar_y_forzar_push()
    elif opcion == "2":
        return eliminar_y_crear_nuevo()
    else:
        print_color("⏭️  Operación cancelada", Colores.AMARILLO)
        return True

def conectar_y_forzar_push():
    """Conecta con repositorio existente y hace force push"""
    print_color("\n🔗 SOLUCIÓN RÁPIDA: Conectando con repositorio existente", Colores.CIAN, True)
    
    # Obtener el nombre del usuario de GitHub
    stdout, stderr, code = ejecutar_comando("gh api user -q .login", capturar_salida=True)
    usuario_github = stdout.strip() if code == 0 else "tu-usuario"
    
    nombre_repo = os.path.basename(os.getcwd())
    print_color(f"\n📁 Nombre del repositorio: {nombre_repo}", Colores.CIAN)
    
    confirmar = input(f"\n{Colores.NEGRITA}❓ ¿Conectar con 'https://github.com/{usuario_github}/{nombre_repo}.git'? (s/n): {Colores.RESET}").strip().lower()
    
    if confirmar not in ['s', 'si', 'sí', 'y', 'yes']:
        # Permitir URL personalizada
        url_repo = input(f"{Colores.NEGRITA}📝 Ingresa la URL completa del repositorio: {Colores.RESET}").strip()
        if not url_repo:
            print_color("❌ Operación cancelada", Colores.ROJO)
            return False
    else:
        url_repo = f"https://github.com/{usuario_github}/{nombre_repo}.git"
    
    print_color("\n⚙️  Configurando remote origin...", Colores.AZUL)
    
    # Verificar si ya existe un remote
    stdout, _, _ = ejecutar_comando("git remote", capturar_salida=True)
    if "origin" in stdout:
        print_color("⚠️  Ya existe un remote 'origin'", Colores.AMARILLO)
        cambiar = input("¿Quieres reemplazarlo? (s/n): ").strip().lower()
        if cambiar in ['s', 'si', 'sí', 'y', 'yes']:
            ejecutar_comando("git remote remove origin")
        else:
            print_color("⏭️  Operación cancelada", Colores.AMARILLO)
            return False
    
    # Añadir remote
    if ejecutar_comando(f"git remote add origin {url_repo}"):
        print_color("✅ Remote origin configurado", Colores.VERDE)
    else:
        print_color("❌ Error configurando remote", Colores.ROJO)
        return False
    
    # Determinar rama principal
    print_color("\n🔍 Detectando rama principal...", Colores.AZUL)
    rama_actual, _, _ = ejecutar_comando("git branch --show-current", capturar_salida=True)
    
    if not rama_actual:
        rama_actual = "master"
        print_color(f"⚠️  Usando rama por defecto: {rama_actual}", Colores.AMARILLO)
    else:
        print_color(f"✅ Rama actual: {rama_actual}", Colores.VERDE)
    
    # Force push
    print_color("\n⚠️  ADVERTENCIA: Vas a hacer FORCE PUSH", Colores.ROJO, True)
    print_color("   Esto SOBRESCRIBIRÁ todo el historial en GitHub", Colores.ROJO)
    print_color("   con el estado actual de tu repositorio local.", Colores.ROJO)
    
    confirmar = input(f"\n{Colores.NEGRITA}❓ ¿Confirmar force push? (s/n): {Colores.RESET}").strip().lower()
    
    if confirmar in ['s', 'si', 'sí', 'y', 'yes']:
        if ejecutar_comando(f"git push -u origin {rama_actual} --force"):
            print_color("✅ Force push completado exitosamente", Colores.VERDE, True)
            print_color(f"   Repositorio: {url_repo}", Colores.CIAN)
            return True
        else:
            print_color("❌ Error en force push", Colores.ROJO)
            return False
    else:
        print_color("⏭️  Force push cancelado", Colores.AMARILLO)
        return False

def eliminar_y_crear_nuevo():
    """Elimina el repositorio existente y crea uno nuevo"""
    print_color("\n🗑️  ELIMINAR Y CREAR NUEVO REPOSITORIO", Colores.ROJO, True)
    
    # Verificar permisos de eliminación
    print_color("\n🔑 Verificando permisos para eliminar repositorios...", Colores.AZUL)
    
    stdout, stderr, code = ejecutar_comando("gh auth status --show-token", capturar_salida=True, mostrar_error=False)
    
    if "delete_repo" not in stdout:
        print_color("⚠️  No tienes permisos para eliminar repositorios", Colores.AMARILLO)
        print_color("\n📝 Para obtener permisos:", Colores.CIAN)
        print_color("   Ejecuta este comando:", Colores.VERDE)
        print_color("   gh auth refresh -h github.com -s delete_repo", Colores.VERDE)
        
        respuesta = input(f"\n{Colores.NEGRITA}❓ ¿Ejecutar ahora? (s/n): {Colores.RESET}").strip().lower()
        if respuesta in ['s', 'si', 'sí', 'y', 'yes']:
            ejecutar_comando("gh auth refresh -h github.com -s delete_repo")
            print_color("\n✅ Permisos actualizados. Continúa con el proceso.", Colores.VERDE)
        else:
            print_color("⏭️  Operación cancelada", Colores.AMARILLO)
            return False
    
    # Obtener nombre del repositorio a eliminar
    nombre_repo = os.path.basename(os.getcwd())
    usuario_github, _, _ = ejecutar_comando("gh api user -q .login", capturar_salida=True)
    usuario_github = usuario_github.strip() if usuario_github else "ssnkcode"
    
    print_color(f"\n⚠️  VAS A ELIMINAR: {usuario_github}/{nombre_repo}", Colores.ROJO, True)
    print_color("   Esta acción es IRREVERSIBLE", Colores.ROJO, True)
    
    confirmacion1 = input(f"\n{Colores.NEGRITA}❓ ¿Estás SEGURO? Escribe el nombre del repositorio para confirmar: {Colores.RESET}").strip()
    
    if confirmacion1 != nombre_repo:
        print_color("❌ Nombre incorrecto. Operación cancelada.", Colores.ROJO)
        return False
    
    confirmacion2 = input(f"{Colores.NEGRITA}❓ ¿Confirmar eliminación? (sí/NO): {Colores.RESET}").strip().lower()
    
    if confirmacion2 not in ['s', 'si', 'sí', 'y', 'yes']:
        print_color("⏭️  Eliminación cancelada", Colores.AMARILLO)
        return False
    
    # Eliminar repositorio
    print_color("\n⚙️  Eliminando repositorio...", Colores.AZUL)
    if ejecutar_comando(f"gh repo delete {usuario_github}/{nombre_repo} --yes"):
        print_color("✅ Repositorio eliminado correctamente", Colores.VERDE)
        
        # Crear nuevo repositorio
        print_color("\n⚙️  Creando nuevo repositorio...", Colores.AZUL)
        
        # Opciones de visibilidad
        print_color("\n🔒 Visibilidad del nuevo repositorio:", Colores.AMARILLO)
        print_color("   1. Público (visible para todos)", Colores.VERDE)
        print_color("   2. Privado (solo tú y colaboradores)", Colores.ROJO)
        
        visibilidad = input(f"{Colores.NEGRITA}👉 Elige opción (1/2): {Colores.RESET}").strip()
        visibilidad_flag = "--public" if visibilidad == "1" else "--private"
        
        # Descripción
        descripcion = input(f"{Colores.NEGRITA}📝 Descripción del repositorio (opcional): {Colores.RESET}").strip()
        descripcion_flag = f'--description "{descripcion}"' if descripcion else ""
        
        comando = f'gh repo create {nombre_repo} {visibilidad_flag} {descripcion_flag} --source=. --remote=origin --push'
        
        if ejecutar_comando(comando):
            print_color("✅ Nuevo repositorio creado y vinculado correctamente", Colores.VERDE, True)
            print_color(f"   URL: https://github.com/{usuario_github}/{nombre_repo}", Colores.CIAN)
            return True
        else:
            print_color("❌ Error al crear nuevo repositorio", Colores.ROJO)
            return False
    else:
        print_color("❌ Error al eliminar repositorio", Colores.ROJO)
        return False

def crear_repositorio_github():
    """Crea repositorio en GitHub y vincula"""
    print_step("5️⃣", "CREAR REPOSITORIO EN GITHUB")
    
    if not verificar_github_cli():
        print_color("\n⚠️  No se puede continuar sin GitHub CLI configurado", Colores.AMARILLO)
        respuesta = input("¿Quieres continuar de todas formas (solo Git local)? (s/n): ").strip().lower()
        if respuesta in ['s', 'si', 'sí', 'y', 'yes']:
            return True
        return False
    
    # Obtener nombre del directorio actual
    nombre_repo = os.path.basename(os.getcwd())
    print_color(f"\n📁 Nombre sugerido para el repositorio: {nombre_repo}", Colores.CIAN)
    
    nombre_personalizado = input(f"{Colores.NEGRITA}📝 Nombre del repositorio (Enter para usar '{nombre_repo}'): {Colores.RESET}").strip()
    if nombre_personalizado:
        nombre_repo = nombre_personalizado
    
    # Verificar si el repositorio ya existe
    usuario_github, _, _ = ejecutar_comando("gh api user -q .login", capturar_salida=True)
    usuario_github = usuario_github.strip()
    
    if usuario_github:
        stdout, stderr, code = ejecutar_comando(f"gh repo view {usuario_github}/{nombre_repo}", capturar_salida=True, mostrar_error=False)
        if code == 0:
            print_color(f"\n⚠️  El repositorio '{usuario_github}/{nombre_repo}' YA EXISTE", Colores.AMARILLO, True)
            return manejar_repositorio_existente()
    
    # Si no existe, proceder con creación normal
    print_color("\n🔒 Visibilidad del repositorio:", Colores.AMARILLO)
    print_color("   1. Público (visible para todos)", Colores.VERDE)
    print_color("   2. Privado (solo tú y colaboradores)", Colores.ROJO)
    
    visibilidad = input(f"{Colores.NEGRITA}👉 Elige opción (1/2): {Colores.RESET}").strip()
    visibilidad_flag = "--public" if visibilidad == "1" else "--private"
    
    # Descripción
    descripcion = input(f"{Colores.NEGRITA}📝 Descripción del repositorio (opcional): {Colores.RESET}").strip()
    descripcion_flag = f'--description "{descripcion}"' if descripcion else ""
    
    # Crear repositorio
    print_color("\n⚙️  Creando repositorio en GitHub...", Colores.AZUL)
    comando = f'gh repo create {nombre_repo} {visibilidad_flag} {descripcion_flag} --source=. --remote=origin --push'
    
    if ejecutar_comando(comando):
        print_color("✅ Repositorio creado y vinculado correctamente", Colores.VERDE, True)
        print_color(f"   URL: https://github.com/{usuario_github}/{nombre_repo}", Colores.CIAN)
        return True
    else:
        print_color("❌ Error al crear repositorio en GitHub", Colores.ROJO)
        return False

def verificar_estado_final():
    """Verifica el estado final del repositorio"""
    print_step("✅", "VERIFICACIÓN FINAL")
    
    print_color("\n🔍 Estado actual del repositorio:", Colores.CIAN)
    
    # Estado de Git
    print_color("\n📊 Git Status:", Colores.AMARILLO)
    ejecutar_comando("git status", capturar_salida=False)
    
    # Remotos configurados
    print_color("\n🌐 Remotos configurados:", Colores.AMARILLO)
    ejecutar_comando("git remote -v", capturar_salida=False)
    
    # Último commit
    print_color("\n📝 Último commit:", Colores.AMARILLO)
    ejecutar_comando("git log -1 --oneline", capturar_salida=False)

def main():
    """Función principal"""
    try:
        print_header("ASISTENTE AUTOMATIZADO PARA GITHUB")
        print_color("Este programa te guiará en todo el proceso de subir tu proyecto a GitHub", Colores.CIAN)
        
        # PASO 0: Verificar y configurar Git
        if not verificar_y_configurar_git():
            print_color("\n❌ No se pudo configurar Git correctamente", Colores.ROJO, True)
            print_color("   Por favor, configura Git manualmente y vuelve a intentar", Colores.AMARILLO)
            sys.exit(1)
        
        # PASO 1: Cambiar directorio
        if not cambiar_directorio():
            print_color("\n❌ Error en paso 1", Colores.ROJO)
            sys.exit(1)
        
        # PASO 2: Inicializar Git
        if not inicializar_git():
            print_color("\n❌ Error en paso 2", Colores.ROJO)
            sys.exit(1)
        
        # PASO 3: Git add
        if not git_add():
            print_color("\n❌ Error en paso 3", Colores.ROJO)
            sys.exit(1)
        
        # PASO 4: Git commit
        if not git_commit():
            print_color("\n❌ Error en paso 4", Colores.ROJO)
            sys.exit(1)
        
        # PASO 5: Crear repositorio en GitHub
        if not crear_repositorio_github():
            respuesta = input(f"\n{Colores.NEGRITA}¿Quieres continuar sin subir a GitHub? (s/n): {Colores.RESET}").strip().lower()
            if respuesta not in ['s', 'si', 'sí', 'y', 'yes']:
                sys.exit(1)
        
        # Verificación final
        verificar_estado_final()
        
        # Resumen final
        print_header("¡PROCESO COMPLETADO!")
        print_color("✅ Tu proyecto está en GitHub", Colores.VERDE, True)
        print_color("\n📌 Próximos pasos:", Colores.AMARILLO)
        print_color("   • Haz push de más cambios: git push", Colores.AZUL)
        print_color("   • Crea ramas: git checkout -b nueva-rama", Colores.AZUL)
        print_color("   • Actualiza cambios: git pull", Colores.AZUL)
        
    except KeyboardInterrupt:
        print_color("\n\n👋 Proceso interrumpido por el usuario", Colores.AMARILLO)
        sys.exit(0)
    except Exception as e:
        print_color(f"\n❌ Error inesperado: {e}", Colores.ROJO)
        sys.exit(1)

if __name__ == "__main__":
    main()