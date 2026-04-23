import subprocess
import time
import os
import json
import threading
import zipfile
import signal
import sys
import shutil
import glob
from datetime import datetime

# ------------------------------------
#       DEPENDENCIAS
# ------------------------------------
def ensure_package(package):
    try:
        __import__(package)
        return True
    except ImportError:
        print(f"📦 Instalando {package}...")
        try:
            subprocess.check_call([sys.executable, '-m', 'pip', 'install', package, '-q'])
            return True
        except:
            return False

ensure_package('requests')
import requests

# ------------------------------------
#       UI MEJORADA
# ------------------------------------
class UI:
    RESET = '\033[0m'
    BOLD = '\033[1m'
    DIM = '\033[2m'
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    MAGENTA = '\033[95m'
    CYAN = '\033[96m'
    WHITE = '\033[97m'
    ORANGE = '\033[38;5;208m'
    PURPLE = '\033[38;5;129m'
    PINK = '\033[38;5;198m'
    
    @staticmethod
    def box(content, width=52, color=CYAN):
        lines = content.split('\n')
        top = f"{color}╔{'═' * width}╗{UI.RESET}"
        bottom = f"{color}╚{'═' * width}╝{UI.RESET}"
        result = [top]
        for line in lines:
            visible_len = len(line.replace(UI.RESET, '').replace(UI.BOLD, '').replace(UI.DIM, '').replace(UI.RED, '').replace(UI.GREEN, '').replace(UI.YELLOW, '').replace(UI.BLUE, '').replace(UI.MAGENTA, '').replace(UI.CYAN, '').replace(UI.WHITE, '').replace(UI.ORANGE, '').replace(UI.PURPLE, '').replace(UI.PINK, ''))
            padding = max(0, width - visible_len)
            result.append(f"{color}║{UI.RESET} {line}{' ' * padding} {color}║{UI.RESET}")
        result.append(bottom)
        return '\n'.join(result)
    
    @staticmethod
    def banner():
        banner = f"""
{UI.PINK}╔══════════════════════════════════════════════════════════════╗{UI.RESET}
{UI.PINK}║{UI.RESET} {UI.CYAN}███╗░░░███╗███████╗██╗░░██╗██╗░░░██╗░██████╗{UI.RESET} {UI.PINK}║{UI.RESET}
{UI.PINK}║{UI.RESET} {UI.CYAN}████╗░████║██╔════╝╚██╗██╔╝██║░░░██║██╔════╝{UI.RESET} {UI.PINK}║{UI.RESET}
{UI.PINK}║{UI.RESET} {UI.CYAN}██╔████╔██║█████╗░░░╚███╔╝░██║░░░██║╚█████╗░{UI.RESET} {UI.PINK}║{UI.RESET}
{UI.PINK}║{UI.RESET} {UI.CYAN}██║╚██╔╝██║██╔══╝░░░██╔██╗░██║░░░██║░╚═══██╗{UI.RESET} {UI.PINK}║{UI.RESET}
{UI.PINK}║{UI.RESET} {UI.CYAN}██║░╚═╝░██║███████╗██╔╝╚██╗╚██████╔╝██████╔╝{UI.RESET} {UI.PINK}║{UI.RESET}
{UI.PINK}║{UI.RESET} {UI.CYAN}╚═╝░░░░░╚═╝╚══════╝╚═╝░░╚═╝░╚═════╝░╚═════╝░{UI.RESET} {UI.PINK}║{UI.RESET}
{UI.PINK}║{UI.RESET} {UI.ORANGE}🎮 Minecraft Server Manager v2.0 - By MEXUS 🎮{UI.RESET} {UI.PINK}║{UI.RESET}
{UI.PINK}╚══════════════════════════════════════════════════════════════╝{UI.RESET}
"""
        return banner
    
    @staticmethod
    def success(msg): print(f"{UI.GREEN}✔ {msg}{UI.RESET}")
    @staticmethod
    def error(msg): print(f"{UI.RED}✖ {msg}{UI.RESET}")
    @staticmethod
    def warning(msg): print(f"{UI.YELLOW}⚠ {msg}{UI.RESET}")
    @staticmethod
    def info(msg): print(f"{UI.BLUE}ℹ {msg}{UI.RESET}")
    @staticmethod
    def highlight(msg): print(f"{UI.MAGENTA}{msg}{UI.RESET}")
    @staticmethod
    def separator(char='─', length=60, color=YELLOW): print(f"{color}{char * length}{UI.RESET}")

# ------------------------------------
#       CONFIGURACIÓN GLOBAL ÚNICA
# ------------------------------------
class Config:
    _instance = None
    FILE = "mexus_config.json"
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._load()
        return cls._instance
    
    def _load(self):
        self.data = {
            "version": "",
            "type": "paper",
            "ram_min": "2G",
            "ram_max": "4G",
            "auto_backup": True,
            "auto_restart": True
        }
        if os.path.exists(self.FILE):
            try:
                with open(self.FILE, 'r') as f:
                    self.data.update(json.load(f))
            except:
                pass
    
    def save(self):
        with open(self.FILE, 'w') as f:
            json.dump(self.data, f, indent=2)
    
    def get(self, key, default=None):
        return self.data.get(key, default)
    
    def set(self, key, value):
        self.data[key] = value
        self.save()
    
    def is_valid(self):
        """Verifica si hay configuración válida"""
        v = self.get('version', '')
        return v and v.strip() != ""

# ------------------------------------
#       DESCARGADOR
# ------------------------------------
class ServerDownloader:
    @staticmethod
    def get_versions(server_type):
        try:
            if server_type == "paper":
                r = requests.get("https://api.papermc.io/v2/projects/paper")
                versions = sorted(r.json()['versions'], reverse=True)
                versions = [v for v in versions if "1.1.1" <= v <= "1.21.11"]
                return versions
            elif server_type == "fabric":
                r = requests.get("https://meta.fabricmc.net/v2/versions/game")
                versions = [v['version'] for v in r.json() if v['stable']]
                versions = [v for v in versions if "1.1.1" <= v <= "1.21.11"]
                return sorted(versions, reverse=True)
            elif server_type == "vanilla":
                r = requests.get("https://piston-meta.mojang.com/mc/game/version_manifest.json")
                versions = [v['id'] for v in r.json()['versions']]
                versions = [v for v in versions if "1.1.1" <= v <= "1.21.11"]
                return sorted(versions, reverse=True)
            elif server_type == "forge":
                r = requests.get("https://bmclapi2.bangbang93.com/forge/list")
                versions = sorted([v['version'] for v in r.json()], reverse=True)
                # For Forge, versions are like "1.20.1-47.2.0", so filter by MC version part
                versions = [v for v in versions if v.split('-')[0] >= "1.1.1" and v.split('-')[0] <= "1.21.11"]
                return versions
        except:
            return []
    
    @staticmethod
    def download(server_type, version, filename="server.jar"):
        try:
            if server_type == "paper":
                build_url = f"https://api.papermc.io/v2/projects/paper/versions/{version}"
                builds = requests.get(build_url).json()['builds']
                if not builds:
                    return False
                build = builds[-1]
                url = f"https://api.papermc.io/v2/projects/paper/versions/{version}/builds/{build}/downloads/paper-{version}-{build}.jar"
            
            elif server_type == "fabric":
                loader = requests.get("https://meta.fabricmc.net/v2/versions/loader").json()[0]['version']
                url = f"https://meta.fabricmc.net/v2/versions/loader/{version}/{loader}/server/jar"
            
            elif server_type == "vanilla":
                manifest = requests.get("https://piston-meta.mojang.com/mc/game/version_manifest.json").json()
                url = None
                for v in manifest['versions']:
                    if v['id'] == version:
                        pkg = requests.get(v['url']).json()
                        url = pkg['downloads']['server']['url']
                        break
            
            elif server_type == "forge":
                url = f"https://files.minecraftforge.net/net/minecraftforge/forge/{version}/forge-{version}-installer.jar"
            
            if not url:
                return False
            
            UI.info(f"Descargando {server_type} {version}...")
            r = requests.get(url)
            with open(filename, 'wb') as f:
                f.write(r.content)
            return True
            
        except Exception as e:
            UI.error(f"Error: {e}")
            return False

# ------------------------------------
#       GESTOR DEL SERVIDOR
# ------------------------------------
class ServerManager:
    def __init__(self):
        self.config = Config()  # Singleton
        self.process = None
    
    def start(self):
        # RELOAD para asegurar datos actualizados
        self.config._load()
        
        if not self.config.is_valid():
            UI.error("No hay versión configurada")
            UI.info("Ve a 'Cambiar Versión/Tipo' primero (opción 2)")
            return False
        
        version = self.config.get('version')
        server_type = self.config.get('type')
        
        if not os.path.exists("server.jar"):
            UI.info("Descargando servidor...")
            if not ServerDownloader.download(server_type, version):
                UI.error("No se pudo descargar")
                return False
        
        if server_type == "forge":
            UI.info("Instalando Forge...")
            try:
                subprocess.run(["java", "-jar", "server.jar", "--installServer"], check=True)
                jars = glob.glob("forge-*-universal.jar")
                if jars:
                    os.rename(jars[0], "server.jar")
                else:
                    UI.error("No se pudo encontrar el jar del servidor Forge")
                    return False
            except subprocess.CalledProcessError:
                UI.error("Error instalando Forge")
                return False
        
        # Archivos necesarios
        if not os.path.exists("eula.txt"):
            with open("eula.txt", "w") as f:
                f.write("eula=true\n")
        
        # Args Java
        args = [
            f"-Xms{self.config.get('ram_min')}",
            f"-Xmx{self.config.get('ram_max')}",
            "-XX:+UseG1GC",
            "-jar", "server.jar", "nogui"
        ]
        
        UI.success(f"Iniciando {server_type} {version}")
        self.process = subprocess.Popen(
            ["java"] + args,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1
        )
        
        threading.Thread(target=self._read_output, daemon=True).start()
        
        while True:
            try:
                cmd = input()
                if self.process.poll() is None:
                    self.process.stdin.write(cmd + "\n")
                    self.process.stdin.flush()
                    if cmd == "stop":
                        break
            except EOFError:
                break
        
        # Enviar comando stop si no se envió ya
        if self.process and self.process.poll() is None:
            try:
                self.process.stdin.write("stop\n")
                self.process.stdin.flush()
            except:
                pass
        
        # Esperar un poco para que termine gracefully
        time.sleep(5)
        
        # Si aún está corriendo, forzar terminación
        if self.process and self.process.poll() is None:
            UI.warning("Forzando terminación del servidor...")
            self.process.terminate()
            time.sleep(2)
            if self.process.poll() is None:
                self.process.kill()
        
        self.process.wait()
        return True
    
    def _read_output(self):
        while self.process and self.process.poll() is None:
            try:
                line = self.process.stdout.readline()
                if line:
                    print(line, end='')
            except:
                break

# ------------------------------------
#       MENÚ PRINCIPAL
# ------------------------------------
def main():
    config = Config()
    manager = ServerManager()
    
    print(UI.banner())
    print()
    
    while True:
        os.system('clear' if os.name != 'nt' else 'cls')
        
        # Recargar config siempre
        config._load()
        
        version_str = f"{config.get('type').upper()} {config.get('version')}" if config.is_valid() else "No configurado"
        status = "✅ Configurado" if config.is_valid() else "❌ Falta configurar"
        
        header = f"""  🎮  MEXUS.PY - Server Manager
  {status}
  
  📦 {version_str}
  💾 RAM: {config.get('ram_min')} - {config.get('ram_max')}
  🔄 Auto-restart: {'Sí' if config.get('auto_restart') else 'No'}"""
        
        print(UI.box(header))
        print()
        
        options = [
            ("1", "Iniciar Servidor", UI.GREEN),
            ("2", "Cambiar Versión/Tipo", UI.CYAN),
            ("3", "Configurar RAM", UI.YELLOW),
            ("0", "Salir", UI.RED)
        ]
        
        for num, text, color in options:
            print(f"  {color}{num}.{UI.RESET} {text}")
        print()
        
        choice = input(f"{UI.MAGENTA}➤ Selecciona: {UI.RESET}").strip()
        
        if choice == "1":
            if not config.is_valid():
                UI.error("❌ No hay versión configurada")
                UI.info("ℹ Ve a 'Cambiar Versión/Tipo' primero (opción 2)")
                input(f"\n{UI.CYAN}Presiona Enter para continuar...{UI.RESET}")
            else:
                manager.start()
                input(f"\n{UI.CYAN}Presiona Enter para continuar...{UI.RESET}")
            
        elif choice == "2":
            UI.separator()
            print(f"{UI.CYAN}Tipos disponibles: paper, fabric, vanilla, forge{UI.RESET}")
            print(f"{UI.YELLOW}Selecciona el tipo de servidor que deseas instalar.{UI.RESET}")
            UI.separator()
            t = input(f"{UI.MAGENTA}Tipo (default paper): {UI.RESET}").strip() or "paper"
            config.set('type', t)
            
            versions = ServerDownloader.get_versions(t)
            if versions:
                print(f"\n{UI.YELLOW}Versiones disponibles (1.1.1 - 1.21.11):{UI.RESET}")
                UI.separator('─', 40, UI.BLUE)
                for i, v in enumerate(versions[:20], 1):
                    print(f"  {UI.CYAN}{i:2d}.{UI.RESET} {v}")
                UI.separator('─', 40, UI.BLUE)
                try:
                    idx = int(input(f"{UI.MAGENTA}Número de versión: {UI.RESET}")) - 1
                    if 0 <= idx < len(versions):
                        config.set('version', versions[idx])
                        # Borrar jar viejo para forzar reinstalación
                        if os.path.exists("server.jar"):
                            os.remove("server.jar")
                        UI.success(f"✅ Configurado: {t.upper()} {versions[idx]}")
                    else:
                        UI.error("Número inválido")
                except ValueError:
                    UI.error("Entrada inválida")
            else:
                UI.error("No se pudieron obtener las versiones")
            time.sleep(2)
            
        elif choice == "3":
            UI.separator()
            print(f"{UI.YELLOW}Configuración de RAM{UI.RESET}")
            print(f"{UI.CYAN}Presets disponibles:{UI.RESET}")
            print(f"  {UI.GREEN}1.{UI.RESET} 2G - 4G (Recomendado para servidores pequeños)")
            print(f"  {UI.GREEN}2.{UI.RESET} 4G - 8G (Para servidores medianos)")
            print(f"  {UI.GREEN}3.{UI.RESET} Personalizado")
            UI.separator()
            p = input(f"{UI.MAGENTA}Opción: {UI.RESET}").strip()
            if p == "1":
                config.set('ram_min', "2G")
                config.set('ram_max', "4G")
                UI.success("RAM configurada: 2G - 4G")
            elif p == "2":
                config.set('ram_min', "4G")
                config.set('ram_max', "8G")
                UI.success("RAM configurada: 4G - 8G")
            elif p == "3":
                min_ram = input(f"{UI.MAGENTA}RAM mínima (ej: 2G): {UI.RESET}").strip()
                max_ram = input(f"{UI.MAGENTA}RAM máxima (ej: 4G): {UI.RESET}").strip()
                if min_ram and max_ram:
                    config.set('ram_min', min_ram)
                    config.set('ram_max', max_ram)
                    UI.success(f"RAM configurada: {min_ram} - {max_ram}")
                else:
                    UI.error("Configuración inválida")
            else:
                UI.error("Opción inválida")
            time.sleep(2)
                
        elif choice == "0":
            UI.highlight("👋 ¡Hasta luego! Gracias por usar MEXUS.PY")
            break
        
        else:
            UI.error("Opción inválida. Intenta de nuevo.")
            time.sleep(1)

if __name__ == "__main__":
    main()