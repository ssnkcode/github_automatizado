#!/usr/bin/env python3
"""
Instalador automático de Git y GitHub CLI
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

def print_header(texto):
    """Imprime un encabezado bonito"""
    print("\n" + "=" * 70)
    print(f"🔧 {texto}")
    print("=" * 70)

def print_step(paso, texto):
    """Imprime un paso del proceso"""
    print(f"\n📌 {paso}: {texto}")
    print("-" * 50)

def verificar_sudo():
    """Verifica permisos de superusuario en Linux"""
    if platform.system() == "Linux" and os.geteuid() != 0:
        print("🔄 Se requieren permisos de superusuario para instalar en Linux...")
        print("   Reiniciando con sudo...\n")
        
        args = ['sudo', sys.executable] + sys.argv
        os.execvp('sudo', args)
        return False
    return True

def ejecutar_comando(comando, capturar_salida=False, shell=True):
    """Ejecuta un comando y maneja errores"""
    try:
        if capturar_salida:
            resultado = subprocess.run(comando, shell=shell, capture_output=True, text=True)
            return resultado.stdout.strip(), resultado.stderr.strip(), resultado.returncode
        else:
            resultado = subprocess.run(comando, shell=shell)
            return resultado.returncode == 0
    except Exception as e:
        print(f"❌ Error ejecutando comando: {e}")
        return False if not capturar_salida else ("", str(e), 1)

def descargar_archivo(url, destino):
    """Descarga un archivo desde URL"""
    try:
        print(f"📥 Descargando: {url}")
        urllib.request.urlretrieve(url, destino)
        print(f"✅ Descargado: {destino}")
        return True
    except Exception as e:
        print(f"❌ Error descargando: {e}")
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

# ===== DETECCIÓN DE SISTEMA =====
def detectar_sistema():
    """Detecta el sistema operativo"""
    sistema = platform.system()
    print(f"\n💻 Sistema detectado: {sistema}")
    
    if sistema == "Linux":
        distro = obtener_linux_distro()
        print(f"   Distribución: {distro}")
        return "linux", distro
    elif sistema == "Windows":
        return "windows", None
    else:
        return "unknown", None

# ===== FUNCIONES PARA WINDOWS =====
def instalar_git_windows():
    """Instala Git en Windows"""
    print_step("🔧", "Instalando Git en Windows")
    
    # Verificar si ya está instalado
    stdout, _, code = ejecutar_comando("where git", capturar_salida=True)
    if code == 0:
        stdout, _, _ = ejecutar_comando("git --version", capturar_salida=True)
        print(f"✅ Git ya está instalado: {stdout}")
        return True
    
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
        print("❌ No se pudo descargar el instalador de Git")
        return False
    
    print("\n⚙️ Ejecutando instalador de Git...")
    print("   Por favor, sigue las instrucciones del instalador")
    
    # Ejecutar instalador
    if ejecutar_comando(f'start /wait "" "{instalador}" /VERYSILENT /NORESTART', shell=True):
        print("✅ Git instalado correctamente")
        
        # Actualizar PATH
        ejecutar_comando('setx PATH "%PATH%;C:\\Program Files\\Git\\bin"', shell=True)
        
        return True
    else:
        print("❌ Error durante la instalación de Git")
        return False

def instalar_gh_windows():
    """Instala GitHub CLI en Windows"""
    print_step("🔧", "Instalando GitHub CLI en Windows")
    
    # Verificar si ya está instalado
    stdout, _, code = ejecutar_comando("where gh", capturar_salida=True)
    if code == 0:
        stdout, _, _ = ejecutar_comando("gh --version", capturar_salida=True)
        print(f"✅ GitHub CLI ya está instalado: {stdout.splitlines()[0] if stdout else 'Desconocido'}")
        return True
    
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
        print("❌ No se pudo descargar GitHub CLI")
        return False
    
    # Extraer zip
    print("📦 Extrayendo archivos...")
    try:
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(extract_path)
        
        # Encontrar el ejecutable
        for root, dirs, files in os.walk(extract_path):
            if "gh.exe" in files:
                gh_exe = os.path.join(root, "gh.exe")
                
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
                
                print(f"✅ GitHub CLI instalado en: {install_dir}")
                return True
        
        print("❌ No se encontró gh.exe en el archivo descargado")
        return False
        
    except Exception as e:
        print(f"❌ Error extrayendo GitHub CLI: {e}")
        return False

# ===== FUNCIONES PARA LINUX =====
def instalar_git_linux(distro):
    """Instala Git en Linux según la distribución"""
    print_step("🔧", f"Instalando Git en Linux ({distro})")
    
    # Verificar si ya está instalado
    stdout, _, code = ejecutar_comando("which git", capturar_salida=True)
    if code == 0:
        stdout, _, _ = ejecutar_comando("git --version", capturar_salida=True)
        print(f"✅ Git ya está instalado: {stdout}")
        return True
    
    # Instalar según distribución
    if distro in ["ubuntu", "debian", "kali", "linuxmint", "raspbian"]:
        print("📦 Usando apt (Debian/Ubuntu/Kali)")
        cmd = "apt update && apt install -y git"
    elif distro in ["fedora", "centos", "rhel"]:
        print("📦 Usando dnf/yum (Fedora/CentOS/RHEL)")
        cmd = "dnf install -y git" if distro == "fedora" else "yum install -y git"
    elif distro in ["arch", "manjaro"]:
        print("📦 Usando pacman (Arch/Manjaro)")
        cmd = "pacman -S --noconfirm git"
    elif distro in ["opensuse", "suse"]:
        print("📦 Usando zypper (openSUSE)")
        cmd = "zypper install -y git"
    else:
        print("❌ Distribución no reconocida, intentando método genérico")
        cmd = "apt update && apt install -y git || dnf install -y git || yum install -y git || pacman -S --noconfirm git"
    
    if ejecutar_comando(f"sudo {cmd}"):
        print("✅ Git instalado correctamente")
        return True
    else:
        print("❌ Error instalando Git")
        return False

def instalar_gh_linux(distro):
    """Instala GitHub CLI en Linux según la distribución"""
    print_step("🔧", f"Instalando GitHub CLI en Linux ({distro})")
    
    # Verificar si ya está instalado
    stdout, _, code = ejecutar_comando("which gh", capturar_salida=True)
    if code == 0:
        stdout, _, _ = ejecutar_comando("gh --version", capturar_salida=True)
        print(f"✅ GitHub CLI ya está instalado: {stdout.splitlines()[0] if stdout else 'Desconocido'}")
        return True
    
    # Instalar según distribución
    if distro in ["ubuntu", "debian", "kali", "linuxmint", "raspbian"]:
        print("📦 Instalando GitHub CLI en Debian/Ubuntu/Kali...")
        
        # Añadir repositorio de GitHub CLI
        cmds = [
            "curl -fsSL https://cli.github.com/packages/githubcli-archive-keyring.gpg | sudo dd of=/usr/share/keyrings/githubcli-archive-keyring.gpg",
            "sudo chmod go+r /usr/share/keyrings/githubcli-archive-keyring.gpg",
            'echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/githubcli-archive-keyring.gpg] https://cli.github.com/packages stable main" | sudo tee /etc/apt/sources.list.d/github-cli.list > /dev/null',
            "sudo apt update",
            "sudo apt install -y gh"
        ]
        
        for cmd in cmds:
            if not ejecutar_comando(cmd):
                print(f"⚠️ Error en comando: {cmd}")
                # Intentar método alternativo
                return instalar_gh_linux_alternativo()
        
        return True
        
    elif distro in ["fedora", "centos", "rhel"]:
        print("📦 Instalando GitHub CLI en Fedora/CentOS/RHEL...")
        if distro == "fedora":
            cmd = "sudo dnf install -y gh"
        else:
            # Para CentOS/RHEL, añadir repositorio primero
            cmds = [
                "sudo dnf config-manager --add-repo https://cli.github.com/packages/rpm/gh-cli.repo",
                "sudo dnf install -y gh"
            ]
            for cmd in cmds:
                if not ejecutar_comando(cmd):
                    return instalar_gh_linux_alternativo()
        return True
        
    elif distro in ["arch", "manjaro"]:
        print("📦 Instalando GitHub CLI en Arch/Manjaro...")
        return ejecutar_comando("sudo pacman -S --noconfirm github-cli")
        
    elif distro in ["opensuse", "suse"]:
        print("📦 Instalando GitHub CLI en openSUSE...")
        return ejecutar_comando("sudo zypper install -y gh")
    
    else:
        return instalar_gh_linux_alternativo()

def instalar_gh_linux_alternativo():
    """Método alternativo: descargar binario directamente"""
    print("📦 Usando método alternativo: descarga directa del binario")
    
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
        print("❌ No se pudo descargar GitHub CLI")
        return False
    
    # Extraer tar.gz
    print("📦 Extrayendo archivos...")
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
                
                print("✅ GitHub CLI instalado en /usr/local/bin/gh")
                return True
        
        print("❌ No se encontró el binario gh")
        return False
        
    except Exception as e:
        print(f"❌ Error extrayendo GitHub CLI: {e}")
        return False

# ===== FUNCIÓN PRINCIPAL =====
def main():
    """Función principal del instalador"""
    print_header("INSTALADOR DE GIT Y GITHUB CLI")
    
    # Verificar permisos en Linux
    sistema, distro = detectar_sistema()
    
    if sistema == "unknown":
        print("❌ Sistema operativo no soportado")
        sys.exit(1)
    
    if sistema == "linux":
        if not verificar_sudo():
            return
    
    print("\n📋 PLAN DE INSTALACIÓN:")
    print("   1. Git - Sistema de control de versiones")
    print("   2. GitHub CLI - Interfaz de línea de comandos para GitHub")
    
    input("\n⏎ Presiona Enter para comenzar la instalación...")
    
    # Instalar Git
    exito_git = False
    if sistema == "windows":
        exito_git = instalar_git_windows()
    else:  # linux
        exito_git = instalar_git_linux(distro)
    
    if not exito_git:
        print("\n❌ Hubo problemas instalando Git")
        respuesta = input("¿Continuar con la instalación de GitHub CLI? (s/n): ").strip().lower()
        if respuesta not in ['s', 'si', 'sí', 'y', 'yes']:
            sys.exit(1)
    
    # Instalar GitHub CLI
    exito_gh = False
    if sistema == "windows":
        exito_gh = instalar_gh_windows()
    else:  # linux
        exito_gh = instalar_gh_linux(distro)
    
    # Mostrar resumen
    print_header("RESUMEN DE INSTALACIÓN")
    
    # Verificar instalaciones
    print("\n🔍 Verificando instalaciones...")
    
    # Verificar Git
    stdout, _, code = ejecutar_comando("git --version", capturar_salida=True)
    if code == 0:
        print(f"✅ Git: {stdout}")
    else:
        print("❌ Git: No instalado")
    
    # Verificar GitHub CLI
    stdout, _, code = ejecutar_comando("gh --version", capturar_salida=True)
    if code == 0:
        primera_linea = stdout.splitlines()[0] if stdout else "Versión desconocida"
        print(f"✅ GitHub CLI: {primera_linea}")
    else:
        print("❌ GitHub CLI: No instalado")
    
    print("\n" + "=" * 70)
    if exito_git and exito_gh:
        print("🎉 ¡TODO INSTALADO CORRECTAMENTE!")
    elif exito_git:
        print("⚠️ Git instalado, pero GitHub CLI tuvo problemas")
    elif exito_gh:
        print("⚠️ GitHub CLI instalado, pero Git tuvo problemas")
    else:
        print("❌ Hubo problemas con las instalaciones")
    print("=" * 70)
    
    # Instrucciones post-instalación
    if sistema == "windows":
        print("\n📌 NOTA PARA WINDOWS:")
        print("   Es posible que necesites reiniciar la terminal")
        print("   para que los cambios en el PATH tengan efecto.")
    
    print("\n📌 SIGUIENTE PASO:")
    print("   Ejecuta 'gh auth login' para autenticarte en GitHub")
    print("   o usa el asistente 'github_automatizado.py'")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Instalación interrumpida por el usuario")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error inesperado: {e}")
        sys.exit(1)