#!/usr/bin/env python3
"""
Instalador, actualizador y configurador de Git y GitHub CLI
Soporte para Windows y Linux
"""

import os
import sys
import platform
import subprocess
import urllib.request
import zipfile
import tarfile
import shutil
import tempfile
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
    print_color(f"🔧 {texto}", Colores.CIAN, True)
    print_color("=" * 70, Colores.CIAN, True)

def print_step(paso, texto):
    """Imprime un paso del proceso"""
    print_color(f"\n📌 {paso}: {texto}", Colores.AMARILLO, True)
    print_color("-" * 50, Colores.AMARILLO)

def verificar_sudo():
    """Verifica permisos de superusuario en Linux"""
    if platform.system() == "Linux" and os.geteuid() != 0:
        print_color("🔄 Se requieren permisos de superusuario...", Colores.AMARILLO)
        print_color("   Reiniciando con sudo...\n", Colores.AMARILLO)
        
        args = ['sudo', sys.executable] + sys.argv
        os.execvp('sudo', args)
        return False
    return True

def ejecutar_comando(comando, capturar_salida=False, shell=True, mostrar_error=True):
    """Ejecuta un comando y maneja errores"""
    try:
        if capturar_salida:
            resultado = subprocess.run(comando, shell=shell, capture_output=True, text=True)
            return resultado.stdout.strip(), resultado.stderr.strip(), resultado.returncode
        else:
            print_color(f"⚙️ Ejecutando: {comando}", Colores.AZUL)
            resultado = subprocess.run(comando, shell=shell)
            if resultado.returncode == 0:
                print_color("✅ Comando ejecutado correctamente", Colores.VERDE)
            else:
                if mostrar_error:
                    print_color(f"❌ Error (código: {resultado.returncode})", Colores.ROJO)
            return resultado.returncode == 0
    except Exception as e:
        if mostrar_error:
            print_color(f"❌ Error: {e}", Colores.ROJO)
        return False if not capturar_salida else ("", str(e), 1)

def descargar_archivo(url, destino):
    """Descarga un archivo desde URL"""
    try:
        print_color(f"📥 Descargando: {url}", Colores.AZUL)
        urllib.request.urlretrieve(url, destino)
        print_color(f"✅ Descargado: {destino}", Colores.VERDE)
        return True
    except Exception as e:
        print_color(f"❌ Error descargando: {e}", Colores.ROJO)
        return False

def obtener_linux_distro():
    """Detecta la distribución de Linux"""
    try:
        with open("/etc/os-release") as f:
            lines = f.readlines()
        
        info = {}
        for line in lines:
            if '=' in line:
                key, value = line.strip().split('=', 1)
                info[key] = value.strip('"')
        
        if 'ID' in info:
            return info['ID'].lower()
        return "unknown"
    except:
        return "unknown"

def comparar_versiones(v1, v2):
    """Compara dos versiones semánticas"""
    def normalizar(v):
        return [int(x) for x in re.findall(r'\d+', v)]
    
    return normalizar(v1) >= normalizar(v2)

# ===== CONFIGURACIÓN DE IDENTIDAD GIT =====
def configurar_identidad_git():
    """Configura la identidad de usuario en Git"""
    print_step("👤", "CONFIGURACIÓN DE IDENTIDAD GIT")
    
    # Verificar si ya está configurado
    nombre_actual, _, _ = ejecutar_comando("git config --global user.name", capturar_salida=True, mostrar_error=False)
    email_actual, _, _ = ejecutar_comando("git config --global user.email", capturar_salida=True, mostrar_error=False)
    
    if nombre_actual and email_actual:
        print_color(f"\n✅ Identidad actual:", Colores.VERDE)
        print_color(f"   Nombre: {nombre_actual}", Colores.VERDE)
        print_color(f"   Email: {email_actual}", Colores.VERDE)
        
        respuesta = input(f"\n{Colores.NEGRITA}❓ ¿Quieres cambiarla? (s/n): {Colores.RESET}").strip().lower()
        if respuesta not in ['s', 'si', 'sí', 'y', 'yes']:
            return True
    
    print_color("\n📝 CONFIGURACIÓN DE IDENTIDAD", Colores.CIAN, True)
    
    # Obtener información del sistema para sugerencias
    sistema_usuario = getpass.getuser()
    nombre_host = platform.node()
    sugerencia_email = f"{sistema_usuario}@{nombre_host}"
    
    print_color(f"\n💡 Sugerencias:", Colores.AZUL)
    print_color(f"   • Email sugerido: {sugerencia_email}", Colores.AZUL)
    print_color(f"   • Nombre sugerido: {sistema_usuario}", Colores.AZUL)
    
    # Solicitar configuración
    while True:
        nombre = input(f"\n{Colores.NEGRITA}👤 Nombre para Git: {Colores.RESET}").strip()
        if nombre:
            break
        print_color("❌ El nombre no puede estar vacío", Colores.ROJO)
    
    while True:
        email = input(f"{Colores.NEGRITA}📧 Email para Git: {Colores.RESET}").strip()
        if email and '@' in email and '.' in email:
            break
        elif not email:
            print_color("❌ El email no puede estar vacío", Colores.ROJO)
        else:
            print_color("❌ Formato inválido (usuario@dominio.com)", Colores.ROJO)
    
    # Configurar globalmente
    print_color("\n⚙️ Configurando identidad global...", Colores.AZUL)
    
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

# ===== DETECCIÓN DE SISTEMA =====
def detectar_sistema():
    """Detecta el sistema operativo"""
    sistema = platform.system()
    print_color(f"\n💻 Sistema detectado: {sistema}", Colores.CIAN)
    
    if sistema == "Linux":
        distro = obtener_linux_distro()
        print_color(f"   Distribución: {distro}", Colores.CIAN)
        return "linux", distro
    elif sistema == "Windows":
        return "windows", None
    else:
        return "unknown", None

# ===== ACTUALIZACIÓN DE PAQUETES =====
def actualizar_git_windows():
    """Actualiza Git en Windows"""
    print_step("🔄", "Actualizando Git en Windows")
    
    # Obtener versión actual
    stdout, _, code = ejecutar_comando("git --version", capturar_salida=True)
    if code != 0:
        print_color("❌ Git no está instalado", Colores.ROJO)
        return False
    
    version_actual = stdout.replace("git version ", "").strip()
    print_color(f"📦 Versión actual: {version_actual}", Colores.AZUL)
    
    # Obtener última versión disponible
    try:
        import json
        url = "https://api.github.com/repos/git-for-windows/git/releases/latest"
        with urllib.request.urlopen(url) as response:
            data = json.loads(response.read().decode())
            latest_version = data['tag_name'].replace('v', '').replace('.windows.1', '')
            print_color(f"✨ Última versión: {latest_version}", Colores.VERDE)
            
            if comparar_versiones(version_actual, latest_version):
                print_color("✅ Git ya está actualizado", Colores.VERDE)
                return True
    except:
        print_color("⚠️ No se pudo verificar última versión", Colores.AMARILLO)
    
    respuesta = input(f"\n{Colores.NEGRITA}❓ ¿Actualizar Git? (s/n): {Colores.RESET}").strip().lower()
    if respuesta in ['s', 'si', 'sí', 'y', 'yes']:
        # Descargar última versión
        urls = [
            "https://github.com/git-for-windows/git/releases/latest/download/Git-64-bit.exe",
            "https://github.com/git-for-windows/git/releases/download/v2.43.0.windows.1/Git-2.43.0-64-bit.exe"
        ]
        
        temp_dir = tempfile.gettempdir()
        instalador = os.path.join(temp_dir, "git-update.exe")
        
        for url in urls:
            if descargar_archivo(url, instalador):
                break
        else:
            print_color("❌ No se pudo descargar actualización", Colores.ROJO)
            return False
        
        print_color("\n⚙️ Ejecutando actualizador...", Colores.AZUL)
        if ejecutar_comando(f'start /wait "" "{instalador}" /VERYSILENT /NORESTART', shell=True):
            print_color("✅ Git actualizado correctamente", Colores.VERDE)
            return True
    return False

def actualizar_gh_windows():
    """Actualiza GitHub CLI en Windows"""
    print_step("🔄", "Actualizando GitHub CLI en Windows")
    
    stdout, _, code = ejecutar_comando("gh --version", capturar_salida=True)
    if code != 0:
        print_color("❌ GitHub CLI no está instalado", Colores.ROJO)
        return False
    
    version_actual = stdout.splitlines()[0].replace("gh version ", "").strip()
    print_color(f"📦 Versión actual: {version_actual}", Colores.AZUL)
    
    respuesta = input(f"\n{Colores.NEGRITA}❓ ¿Actualizar GitHub CLI? (s/n): {Colores.RESET}").strip().lower()
    if respuesta in ['s', 'si', 'sí', 'y', 'yes']:
        # Eliminar instalación anterior
        install_dir = os.path.expanduser("~\\AppData\\Local\\Programs\\GitHubCLI")
        if os.path.exists(install_dir):
            shutil.rmtree(install_dir)
        
        # Instalar nueva versión
        return instalar_gh_windows()
    return False

def actualizar_git_linux(distro):
    """Actualiza Git en Linux"""
    print_step("🔄", f"Actualizando Git en Linux ({distro})")
    
    stdout, _, code = ejecutar_comando("git --version", capturar_salida=True)
    if code != 0:
        print_color("❌ Git no está instalado", Colores.ROJO)
        return False
    
    version_actual = stdout.replace("git version ", "").strip()
    print_color(f"📦 Versión actual: {version_actual}", Colores.AZUL)
    
    respuesta = input(f"\n{Colores.NEGRITA}❓ ¿Actualizar Git? (s/n): {Colores.RESET}").strip().lower()
    if respuesta not in ['s', 'si', 'sí', 'y', 'yes']:
        return False
    
    if distro in ["ubuntu", "debian", "kali", "linuxmint"]:
        cmd = "apt update && apt upgrade -y git"
    elif distro in ["fedora"]:
        cmd = "dnf upgrade -y git"
    elif distro in ["centos", "rhel"]:
        cmd = "yum update -y git"
    elif distro in ["arch", "manjaro"]:
        cmd = "pacman -Syu --noconfirm git"
    elif distro in ["opensuse", "suse"]:
        cmd = "zypper update -y git"
    else:
        cmd = "apt update && apt upgrade -y git || dnf upgrade -y git || yum update -y git"
    
    if ejecutar_comando(f"sudo {cmd}"):
        print_color("✅ Git actualizado correctamente", Colores.VERDE)
        return True
    return False

def actualizar_gh_linux(distro):
    """Actualiza GitHub CLI en Linux"""
    print_step("🔄", f"Actualizando GitHub CLI en Linux ({distro})")
    
    stdout, _, code = ejecutar_comando("gh --version", capturar_salida=True)
    if code != 0:
        print_color("❌ GitHub CLI no está instalado", Colores.ROJO)
        return False
    
    version_actual = stdout.splitlines()[0].replace("gh version ", "").strip()
    print_color(f"📦 Versión actual: {version_actual}", Colores.AZUL)
    
    respuesta = input(f"\n{Colores.NEGRITA}❓ ¿Actualizar GitHub CLI? (s/n): {Colores.RESET}").strip().lower()
    if respuesta not in ['s', 'si', 'sí', 'y', 'yes']:
        return False
    
    if distro in ["ubuntu", "debian", "kali", "linuxmint"]:
        cmd = "apt update && apt upgrade -y gh"
    elif distro in ["fedora"]:
        cmd = "dnf upgrade -y gh"
    elif distro in ["arch", "manjaro"]:
        cmd = "pacman -Syu --noconfirm github-cli"
    else:
        # Si no hay actualización por gestor, reinstalar
        print_color("📦 Reinstalando última versión...", Colores.AZUL)
        os.system("sudo rm -f /usr/local/bin/gh")
        return instalar_gh_linux(distro)
    
    if ejecutar_comando(f"sudo {cmd}"):
        print_color("✅ GitHub CLI actualizado correctamente", Colores.VERDE)
        return True
    return False

# ===== FUNCIONES PARA WINDOWS =====
def instalar_git_windows():
    """Instala Git en Windows"""
    print_step("🔧", "Instalando Git en Windows")
    
    # Verificar si ya está instalado
    stdout, _, code = ejecutar_comando("where git", capturar_salida=True)
    if code == 0:
        stdout, _, _ = ejecutar_comando("git --version", capturar_salida=True)
        print_color(f"✅ Git ya está instalado: {stdout}", Colores.VERDE)
        return actualizar_git_windows()
    
    # URLs de descarga para Git Windows
    urls = [
        "https://github.com/git-for-windows/git/releases/download/v2.43.0.windows.1/Git-2.43.0-64-bit.exe",
        "https://github.com/git-for-windows/git/releases/download/v2.42.0.windows.2/Git-2.42.0.2-64-bit.exe"
    ]
    
    temp_dir = tempfile.gettempdir()
    instalador = os.path.join(temp_dir, "git-installer.exe")
    
    for url in urls:
        if descargar_archivo(url, instalador):
            break
    else:
        print_color("❌ No se pudo descargar el instalador de Git", Colores.ROJO)
        return False
    
    print_color("\n⚙️ Ejecutando instalador de Git...", Colores.AZUL)
    
    if ejecutar_comando(f'start /wait "" "{instalador}" /VERYSILENT /NORESTART', shell=True):
        print_color("✅ Git instalado correctamente", Colores.VERDE)
        
        # Actualizar PATH
        ejecutar_comando('setx PATH "%PATH%;C:\\Program Files\\Git\\bin"', shell=True)
        
        return True
    else:
        print_color("❌ Error durante la instalación de Git", Colores.ROJO)
        return False

def instalar_gh_windows():
    """Instala GitHub CLI en Windows"""
    print_step("🔧", "Instalando GitHub CLI en Windows")
    
    # Verificar si ya está instalado
    stdout, _, code = ejecutar_comando("where gh", capturar_salida=True)
    if code == 0:
        stdout, _, _ = ejecutar_comando("gh --version", capturar_salida=True)
        print_color(f"✅ GitHub CLI ya está instalado", Colores.VERDE)
        return actualizar_gh_windows()
    
    # URLs de descarga para GitHub CLI Windows
    urls = [
        "https://github.com/cli/cli/releases/download/v2.45.0/gh_2.45.0_windows_amd64.zip",
        "https://github.com/cli/cli/releases/download/v2.44.1/gh_2.44.1_windows_amd64.zip"
    ]
    
    temp_dir = tempfile.gettempdir()
    zip_path = os.path.join(temp_dir, "gh-windows.zip")
    extract_path = os.path.join(temp_dir, "gh-extract")
    
    for url in urls:
        if descargar_archivo(url, zip_path):
            break
    else:
        print_color("❌ No se pudo descargar GitHub CLI", Colores.ROJO)
        return False
    
    # Extraer zip
    print_color("📦 Extrayendo archivos...", Colores.AZUL)
    try:
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(extract_path)
        
        # Encontrar el ejecutable
        for root, dirs, files in os.walk(extract_path):
            if "gh.exe" in files:
                # Crear directorio de instalación
                install_dir = os.path.expanduser("~\\AppData\\Local\\Programs\\GitHubCLI")
                os.makedirs(install_dir, exist_ok=True)
                
                # Copiar archivos
                for item in os.listdir(root):
                    s = os.path.join(root, item)
                    d = os.path.join(install_dir, item)
                    if os.path.isdir(s):
                        shutil.copytree(s, d, dirs_exist_ok=True)
                    else:
                        shutil.copy2(s, d)
                
                # Actualizar PATH
                ejecutar_comando(f'setx PATH "%PATH%;{install_dir}"', shell=True)
                
                print_color(f"✅ GitHub CLI instalado en: {install_dir}", Colores.VERDE)
                return True
        
        print_color("❌ No se encontró gh.exe", Colores.ROJO)
        return False
        
    except Exception as e:
        print_color(f"❌ Error extrayendo: {e}", Colores.ROJO)
        return False

# ===== FUNCIONES PARA LINUX =====
def instalar_git_linux(distro):
    """Instala Git en Linux según la distribución"""
    print_step("🔧", f"Instalando Git en Linux ({distro})")
    
    # Verificar si ya está instalado
    stdout, _, code = ejecutar_comando("which git", capturar_salida=True)
    if code == 0:
        stdout, _, _ = ejecutar_comando("git --version", capturar_salida=True)
        print_color(f"✅ Git ya está instalado: {stdout}", Colores.VERDE)
        return actualizar_git_linux(distro)
    
    # Instalar según distribución
    if distro in ["ubuntu", "debian", "kali", "linuxmint", "raspbian"]:
        print_color("📦 Usando apt", Colores.AZUL)
        cmd = "apt update && apt install -y git"
    elif distro in ["fedora", "centos", "rhel"]:
        print_color("📦 Usando dnf/yum", Colores.AZUL)
        cmd = "dnf install -y git" if distro == "fedora" else "yum install -y git"
    elif distro in ["arch", "manjaro"]:
        print_color("📦 Usando pacman", Colores.AZUL)
        cmd = "pacman -S --noconfirm git"
    elif distro in ["opensuse", "suse"]:
        print_color("📦 Usando zypper", Colores.AZUL)
        cmd = "zypper install -y git"
    else:
        print_color("⚠️ Distribución no reconocida, método genérico", Colores.AMARILLO)
        cmd = "apt update && apt install -y git || dnf install -y git || yum install -y git || pacman -S --noconfirm git"
    
    if ejecutar_comando(f"sudo {cmd}"):
        print_color("✅ Git instalado correctamente", Colores.VERDE)
        return True
    else:
        print_color("❌ Error instalando Git", Colores.ROJO)
        return False

def instalar_gh_linux(distro):
    """Instala GitHub CLI en Linux según la distribución"""
    print_step("🔧", f"Instalando GitHub CLI en Linux ({distro})")
    
    # Verificar si ya está instalado
    stdout, _, code = ejecutar_comando("which gh", capturar_salida=True)
    if code == 0:
        stdout, _, _ = ejecutar_comando("gh --version", capturar_salida=True)
        print_color(f"✅ GitHub CLI ya está instalado", Colores.VERDE)
        return actualizar_gh_linux(distro)
    
    # Instalar según distribución
    if distro in ["ubuntu", "debian", "kali", "linuxmint", "raspbian"]:
        print_color("📦 Instalando GitHub CLI en Debian/Ubuntu/Kali...", Colores.AZUL)
        
        cmds = [
            "curl -fsSL https://cli.github.com/packages/githubcli-archive-keyring.gpg | sudo dd of=/usr/share/keyrings/githubcli-archive-keyring.gpg",
            "sudo chmod go+r /usr/share/keyrings/githubcli-archive-keyring.gpg",
            'echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/githubcli-archive-keyring.gpg] https://cli.github.com/packages stable main" | sudo tee /etc/apt/sources.list.d/github-cli.list > /dev/null',
            "sudo apt update",
            "sudo apt install -y gh"
        ]
        
        for cmd in cmds:
            if not ejecutar_comando(cmd):
                print_color(f"⚠️ Error en comando, usando método alternativo", Colores.AMARILLO)
                return instalar_gh_linux_alternativo()
        
        return True
        
    elif distro in ["fedora", "centos", "rhel"]:
        print_color("📦 Instalando GitHub CLI en Fedora/CentOS/RHEL...", Colores.AZUL)
        if distro == "fedora":
            cmd = "sudo dnf install -y gh"
        else:
            cmds = [
                "sudo dnf config-manager --add-repo https://cli.github.com/packages/rpm/gh-cli.repo",
                "sudo dnf install -y gh"
            ]
            for cmd in cmds:
                if not ejecutar_comando(cmd):
                    return instalar_gh_linux_alternativo()
        return True
        
    elif distro in ["arch", "manjaro"]:
        print_color("📦 Instalando GitHub CLI en Arch/Manjaro...", Colores.AZUL)
        return ejecutar_comando("sudo pacman -S --noconfirm github-cli")
        
    elif distro in ["opensuse", "suse"]:
        print_color("📦 Instalando GitHub CLI en openSUSE...", Colores.AZUL)
        return ejecutar_comando("sudo zypper install -y gh")
    
    else:
        return instalar_gh_linux_alternativo()

def instalar_gh_linux_alternativo():
    """Método alternativo: descargar binario directamente"""
    print_color("📦 Usando método alternativo: descarga directa", Colores.AZUL)
    
    # Detectar arquitectura
    arch = platform.machine()
    if "x86_64" in arch or "amd64" in arch:
        gh_arch = "amd64"
    elif "aarch64" in arch or "arm64" in arch:
        gh_arch = "arm64"
    else:
        gh_arch = "386"
    
    # URLs de descarga
    urls = [
        f"https://github.com/cli/cli/releases/download/v2.45.0/gh_2.45.0_linux_{gh_arch}.tar.gz",
        f"https://github.com/cli/cli/releases/download/v2.44.1/gh_2.44.1_linux_{gh_arch}.tar.gz"
    ]
    
    temp_dir = tempfile.gettempdir()
    tar_path = os.path.join(temp_dir, "gh-linux.tar.gz")
    extract_path = os.path.join(temp_dir, "gh-extract")
    
    for url in urls:
        if descargar_archivo(url, tar_path):
            break
    else:
        print_color("❌ No se pudo descargar GitHub CLI", Colores.ROJO)
        return False
    
    # Extraer tar.gz
    print_color("📦 Extrayendo archivos...", Colores.AZUL)
    try:
        with tarfile.open(tar_path, 'r:gz') as tar:
            tar.extractall(extract_path)
        
        # Encontrar el ejecutable
        for root, dirs, files in os.walk(extract_path):
            if "gh" in files:
                gh_bin = os.path.join(root, "gh")
                
                # Instalar en /usr/local/bin
                os.system(f"sudo cp {gh_bin} /usr/local/bin/")
                os.system("sudo chmod +x /usr/local/bin/gh")
                
                print_color("✅ GitHub CLI instalado en /usr/local/bin/gh", Colores.VERDE)
                return True
        
        print_color("❌ No se encontró el binario gh", Colores.ROJO)
        return False
        
    except Exception as e:
        print_color(f"❌ Error extrayendo: {e}", Colores.ROJO)
        return False

# ===== MENÚ PRINCIPAL =====
def mostrar_menu():
    """Muestra el menú principal"""
    print_header("INSTALADOR, ACTUALIZADOR Y CONFIGURADOR")
    print_color("¿Qué quieres hacer?", Colores.CIAN, True)
    print_color("   1️⃣  🚀 Instalar Git y GitHub CLI", Colores.VERDE)
    print_color("   2️⃣  🔄 Actualizar Git y GitHub CLI", Colores.AZUL)
    print_color("   3️⃣  👤 Configurar identidad de Git", Colores.MAGENTA)
    print_color("   4️⃣  📦 Hacer todo (instalar/actualizar + configurar)", Colores.CIAN)
    print_color("   5️⃣  ❌ Salir", Colores.ROJO)
    
    opcion = input(f"\n{Colores.NEGRITA}👉 Elige una opción (1-5): {Colores.RESET}").strip()
    return opcion

# ===== FUNCIÓN PRINCIPAL =====
def main():
    """Función principal del instalador"""
    try:
        while True:
            opcion = mostrar_menu()
            
            if opcion == "5":
                print_color("\n� ¡Hasta luego!", Colores.VERDE)
                break
            
            # Verificar permisos en Linux solo si es necesario
            sistema, distro = detectar_sistema()
            
            if sistema == "unknown":
                print_color("❌ Sistema operativo no soportado", Colores.ROJO)
                continue
            
            if sistema == "linux" and opcion in ["1", "2", "4"]:
                if not verificar_sudo():
                    continue
            
            # Procesar opción elegida
            if opcion == "1":  # Instalar
                print_header("INSTALACIÓN DE GIT Y GITHUB CLI")
                
                # Instalar Git
                exito_git = False
                if sistema == "windows":
                    exito_git = instalar_git_windows()
                else:
                    exito_git = instalar_git_linux(distro)
                
                # Instalar GitHub CLI
                exito_gh = False
                if sistema == "windows":
                    exito_gh = instalar_gh_windows()
                else:
                    exito_gh = instalar_gh_linux(distro)
                
                # Mostrar resultado
                print_header("RESULTADO DE INSTALACIÓN")
                if exito_git and exito_gh:
                    print_color("🎉 ¡Todo instalado correctamente!", Colores.VERDE, True)
                elif exito_git:
                    print_color("⚠️ Git instalado, GitHub CLI con problemas", Colores.AMARILLO)
                elif exito_gh:
                    print_color("⚠️ GitHub CLI instalado, Git con problemas", Colores.AMARILLO)
                else:
                    print_color("❌ Problemas con las instalaciones", Colores.ROJO)
            
            elif opcion == "2":  # Actualizar
                print_header("ACTUALIZACIÓN DE GIT Y GITHUB CLI")
                
                # Actualizar Git
                if sistema == "windows":
                    actualizar_git_windows()
                else:
                    actualizar_git_linux(distro)
                
                # Actualizar GitHub CLI
                if sistema == "windows":
                    actualizar_gh_windows()
                else:
                    actualizar_gh_linux(distro)
                
                print_color("\n✅ Proceso de actualización completado", Colores.VERDE)
            
            elif opcion == "3":  # Configurar identidad
                configurar_identidad_git()
            
            elif opcion == "4":  # Hacer todo
                print_header("PROCESO COMPLETO")
                
                # Instalar/Actualizar Git
                if sistema == "windows":
                    instalar_git_windows()
                else:
                    instalar_git_linux(distro)
                
                # Instalar/Actualizar GitHub CLI
                if sistema == "windows":
                    instalar_gh_windows()
                else:
                    instalar_gh_linux(distro)
                
                # Configurar identidad
                configurar_identidad_git()
                
                print_color("\n🎉 ¡Proceso completado!", Colores.VERDE, True)
            
            else:
                print_color("❌ Opción no válida", Colores.ROJO)
                continue
            
            # Verificaciones finales
            print_header("VERIFICACIÓN FINAL")
            
            # Verificar Git
            stdout, _, code = ejecutar_comando("git --version", capturar_salida=True)
            if code == 0:
                print_color(f"✅ Git: {stdout}", Colores.VERDE)
            else:
                print_color("❌ Git: No instalado", Colores.ROJO)
            
            # Verificar GitHub CLI
            stdout, _, code = ejecutar_comando("gh --version", capturar_salida=True)
            if code == 0:
                primera_linea = stdout.splitlines()[0] if stdout else "Versión desconocida"
                print_color(f"✅ GitHub CLI: {primera_linea}", Colores.VERDE)
            else:
                print_color("❌ GitHub CLI: No instalado", Colores.ROJO)
            
            # Verificar identidad Git
            nombre, _, _ = ejecutar_comando("git config --global user.name", capturar_salida=True, mostrar_error=False)
            email, _, _ = ejecutar_comando("git config --global user.email", capturar_salida=True, mostrar_error=False)
            
            if nombre and email:
                print_color(f"✅ Identidad Git: {nombre} <{email}>", Colores.VERDE)
            else:
                print_color("⚠️ Identidad Git: No configurada", Colores.AMARILLO)
            
            input(f"\n{Colores.NEGRITA}⏎ Presiona Enter para continuar...{Colores.RESET}")
    
    except KeyboardInterrupt:
        print_color("\n\n👋 Proceso interrumpido por el usuario", Colores.AMARILLO)
        sys.exit(0)
    except Exception as e:
        print_color(f"\n❌ Error inesperado: {e}", Colores.ROJO)
        sys.exit(1)

if __name__ == "__main__":
    main()