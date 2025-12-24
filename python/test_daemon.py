#!/usr/bin/env python3
"""
Script de test pour le daemon input_daemon.py
Envoie des commandes de test pour valider le fonctionnement
"""

import json
import subprocess
import time
import sys

def send_command(process, command):
    """
    Envoie une commande au daemon
    
    Args:
        process: Processus du daemon
        command (dict): Commande à envoyer
    """
    json_str = json.dumps(command) + '\n'
    process.stdin.write(json_str)
    process.stdin.flush()
    time.sleep(0.5)  # Attendre l'exécution

def test_daemon():
    """Test interactif du daemon"""
    
    print("=" * 60)
    print("  🧪 Test du daemon Python - Smart Remote Web")
    print("=" * 60)
    print()
    print("Ce script va tester les fonctionnalités du daemon.")
    print("Assurez-vous que votre souris est visible à l'écran.")
    print()
    input("Appuyez sur Entrée pour commencer...")
    
    # Démarrer le daemon
    print("\n🚀 Démarrage du daemon...")
    try:
        daemon = subprocess.Popen(
            ['python', 'input_daemon.py'],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1
        )
    except Exception as e:
        print(f"❌ Impossible de démarrer le daemon: {e}")
        sys.exit(1)
    
    time.sleep(1)  # Attendre le démarrage
    
    try:
        # Test 1: Déplacement souris
        print("\n📍 Test 1: Déplacement de la souris")
        print("   La souris va se déplacer en carré...")
        
        movements = [
            (100, 0),   # Droite
            (0, 100),   # Bas
            (-100, 0),  # Gauche
            (0, -100),  # Haut
        ]
        
        for dx, dy in movements:
            send_command(daemon, {
                'type': 'mouse_move',
                'dx': dx,
                'dy': dy
            })
            print(f"   → Déplacement: ({dx}, {dy})")
        
        print("   ✅ Test mouvement terminé")
        
        # Test 2: Clic gauche
        print("\n🖱️  Test 2: Clic gauche")
        input("   Placez votre souris sur un élément cliquable, puis Entrée...")
        send_command(daemon, {
            'type': 'click',
            'button': 'left'
        })
        print("   ✅ Clic gauche effectué")
        
        # Test 3: Clic droit
        print("\n🖱️  Test 3: Clic droit")
        input("   Prêt pour le clic droit ? Appuyez sur Entrée...")
        send_command(daemon, {
            'type': 'click',
            'button': 'right'
        })
        print("   ✅ Clic droit effectué")
        
        # Test 4: Double-clic
        print("\n🖱️  Test 4: Double-clic")
        input("   Prêt pour le double-clic ? Appuyez sur Entrée...")
        send_command(daemon, {
            'type': 'double_click',
            'button': 'left'
        })
        print("   ✅ Double-clic effectué")
        
        # Test 5: Scroll
        print("\n📜 Test 5: Scroll")
        input("   Placez votre souris sur une fenêtre scrollable, puis Entrée...")
        print("   Scroll vers le bas...")
        for _ in range(3):
            send_command(daemon, {
                'type': 'scroll',
                'dx': 0,
                'dy': -2
            })
        time.sleep(0.5)
        print("   Scroll vers le haut...")
        for _ in range(3):
            send_command(daemon, {
                'type': 'scroll',
                'dx': 0,
                'dy': 2
            })
        print("   ✅ Scroll terminé")
        
        # Test 6: Frappe clavier
        print("\n⌨️  Test 6: Frappe clavier")
        input("   Cliquez sur un champ texte, puis Entrée...")
        send_command(daemon, {
            'type': 'keyboard_type',
            'text': 'Hello from Smart Remote Web!'
        })
        print("   ✅ Texte tapé")
        
        # Test 7: Touche spéciale
        print("\n⌨️  Test 7: Touche Entrée")
        time.sleep(1)
        send_command(daemon, {
            'type': 'keyboard_press',
            'key': 'enter'
        })
        print("   ✅ Touche Entrée pressée")
        
        print("\n" + "=" * 60)
        print("  ✅ Tous les tests sont terminés !")
        print("=" * 60)
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Test interrompu par l'utilisateur")
    except Exception as e:
        print(f"\n❌ Erreur pendant les tests: {e}")
    finally:
        print("\n🛑 Arrêt du daemon...")
        daemon.terminate()
        daemon.wait()
        print("   Daemon arrêté")

if __name__ == '__main__':
    test_daemon()