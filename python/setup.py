#!/usr/bin/env python3
"""
Script d'installation automatique pour Smart Remote Web
Crée l'environnement virtuel et installe les dépendances
"""

import subprocess
import sys
import os
from pathlib import Path

def print_header(message):
    """Affiche un en-tête formaté"""
    print("\n" + "=" * 60)
    print(f"  {message}")
    print("=" * 60 + "\n")

def run_command(command, description):
    """
    Exécute une commande et affiche le résultat
    
    Args:
        command (list): Commande à exécuter
        description (str): Description de l'action
    
    Returns:
        bool: True si succès, False sinon
    """
    print(f"📦 {description}...")
    try:
        result = subprocess.run(
            command,
            check=True,
            capture_output=True,
            text=True
        )
        print(f"✅ {description} - OK")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} - ÉCHEC")
        print(f"Erreur: {e.stderr}")
        return False

def setup_venv():
    """Crée et configure l'environnement virtuel Python"""
    
    print_header("🔧 Configuration de l'environnement Python")
    
    # Vérifier Python
    print("🔍 Vérification de Python...")
    try:
        version = subprocess.check_output(
            [sys.executable, '--version'],
            text=True
        ).strip()
        print(f"✅ Python trouvé: {version}")
    except Exception as e:
        print(f"❌ Python non trouvé: {e}")
        return False
    
    # Vérifier si venv existe déjà
    venv_path = Path('venv')
    if venv_path.exists():
        print("⚠️  L'environnement virtuel existe déjà")
        response = input("   Voulez-vous le recréer ? (o/N): ").lower()
        if response == 'o':
            print("🗑️  Suppression de l'ancien venv...")
            import shutil
            shutil.rmtree(venv_path)
        else:
            print("   Conservation de l'environnement existant")
            return True
    
    # Créer venv
    if not run_command(
        [sys.executable, '-m', 'venv', 'venv'],
        "Création de l'environnement virtuel"
    ):
        return False
    
    # Déterminer le chemin de pip
    if os.name == 'nt':  # Windows
        pip_path = venv_path / 'Scripts' / 'pip'
        python_path = venv_path / 'Scripts' / 'python'
    else:  # Linux/Mac
        pip_path = venv_path / 'bin' / 'pip'
        python_path = venv_path / 'bin' / 'python'
    
    # Mettre à jour pip
    if not run_command(
        [str(python_path), '-m', 'pip', 'install', '--upgrade', 'pip'],
        "Mise à jour de pip"
    ):
        return False
    
    # Installer les dépendances
    if not run_command(
        [str(pip_path), 'install', '-r', 'requirements.txt'],
        "Installation des dépendances Python"
    ):
        return False
    
    # Vérifier l'installation
    print("\n🔍 Vérification des packages installés:")
    subprocess.run([str(pip_path), 'list'])
    
    return True

def test_imports():
    """Test l'importation des modules requis"""
    
    print_header("🧪 Test des imports Python")
    
    venv_path = Path('venv')
    if os.name == 'nt':
        python_path = venv_path / 'Scripts' / 'python'
    else:
        python_path = venv_path / 'bin' / 'python'
    
    test_script = """
import sys
try:
    from pynput.mouse import Controller as MouseController
    from pynput.keyboard import Controller as KeyboardController
    print("✅ pynput importé avec succès")
    
    import pyautogui
    print("✅ pyautogui importé avec succès")
    
    print("✅ Tous les modules sont fonctionnels")
    sys.exit(0)
except ImportError as e:
    print(f"❌ Erreur d'import: {e}")
    sys.exit(1)
"""
    
    try:
        result = subprocess.run(
            [str(python_path), '-c', test_script],
            capture_output=True,
            text=True,
            check=True
        )
        print(result.stdout)
        return True
    except subprocess.CalledProcessError as e:
        print(e.stdout)
        print(e.stderr)
        return False

def print_instructions():
    """Affiche les instructions finales"""
    
    print_header("✅ Installation terminée !")
    
    print("Pour activer l'environnement virtuel:\n")
    
    if os.name == 'nt':
        print("  venv\\Scripts\\activate\n")
    else:
        print("  source venv/bin/activate\n")
    
    print("Pour tester le daemon:")
    print("  python input_daemon.py\n")
    
    print("Pour démarrer le serveur complet:")
    print("  cd ../scripts")
    print("  ./start.sh\n")

def main():
    """Point d'entrée principal"""
    
    print_header("🎮 Smart Remote Web - Installation Python")
    
    # Vérifier qu'on est dans le bon dossier
    if not Path('requirements.txt').exists():
        print("❌ Erreur: requirements.txt non trouvé")
        print("   Assurez-vous d'être dans le dossier 'python/'")
        sys.exit(1)
    
    # Setup venv
    if not setup_venv():
        print("\n❌ Échec de l'installation")
        sys.exit(1)
    
    # Test imports
    if not test_imports():
        print("\n⚠️  Installation réussie mais les tests ont échoué")
        print("   Vérifiez les dépendances système (xdotool, etc.)")
    
    # Instructions finales
    print_instructions()

if __name__ == '__main__':
    main()