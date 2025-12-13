import time
import random
import logging
from config import *
from casino import Casino
from models import Player, Goose, WarGoose, HonkGoose

def main():
    logging.basicConfig(level=logging.INFO, format='%(message)s')
    random.seed(42)
    
    casino = Casino()

    print("\n--- REGISTRATION PHASE ---")
    
    players_data = [
        ("Lidik", 1500, 100, 0.0, 25),
        ("Mellstroy", 1000, 100, 0.2, 15),
        ("Kostya", 2000, 100, 0.0, 30),
        ("Aboba", 1200, 100, 0.1, 20),
        ("Balbes", 1000, 100, 0.0, 40) 
    ]

    for name, bal, hp, panic, atk in players_data:
        p = Player(name, balance=bal, hp=hp, panic_level=panic, attack_power=atk)
        casino.register_player(p)

    gooses = [
        Goose("Goy", honk_volume=5, hp=20),
        Goose("Gangsta", honk_volume=3, hp=15),
        WarGoose("Terminator", attack_power=15, honk_volume=10, hp=40),
        WarGoose("Rambo", attack_power=20, honk_volume=8, hp=35),
        HonkGoose("Bozo", honk_volume=12, hp=25),
        HonkGoose("Balbes", honk_volume=15, hp=20)
    ]

    for g in gooses:
        casino.register_goose(g)

    print("\n--- SIMULATION START ---")
    step = 1
    
    dead_players = []
    bankrupt_players = []
    dead_gooses = []

    while step <= MAX_STEPS and casino.players:
        print(f"\n=== STEP {step} ===")
        logs = casino.step()
        
        casino_dead = False
        for log in logs:
            logging.info(log)
            if "CASINO WENT BANKRUPT" in log:
                casino_dead = True
            
            if "ELIMINATION: Player" in log:
                parts = log.split()
                name = parts[2]
                if "DIED" in log:
                    dead_players.append(name)
                elif "BANKRUPT" in log:
                    bankrupt_players.append(name)
            
            if "ELIMINATION: Goose" in log:
                parts = log.split()
                name = parts[2]
                dead_gooses.append(name)
        
        if casino_dead:
            print("\n!!! PLAYERS BROKE THE CASINO! VICTORY! !!!")
            break

        if not casino.players:
            break
            
        step += 1
        time.sleep(SIMULATION_DELAY) 

    print("\n--- GAME OVER ---")
    print(f"Total Steps: {step - 1}")
    
    if casino.players:
        print("\nSURVIVORS (WINNERS):")
        for p in casino.players:
            print(f"- {p.name}: Balance={p.balance}, HP={p.hp}, Panic={p.panic_level:.2f}")
    else:
        print("\nCASINO WINS! All players eliminated.")

    if dead_players:
        print(f"\nDEAD PLAYERS ({len(dead_players)}):")
        print(", ".join(dead_players))
        
    if bankrupt_players:
        print(f"\nBANKRUPT PLAYERS ({len(bankrupt_players)}):")
        print(", ".join(bankrupt_players))

    if dead_gooses:
        print(f"\nKILLED GOOSES ({len(dead_gooses)}):")
        print(", ".join(dead_gooses))

    print("\nGOOSE STATS (Income/Status):")
    all_goose_names = set(casino.goose_income.keys())
    live_goose_names = {g.name for g in casino.gooses}
    
    for name in all_goose_names:
        status = "ALIVE" if name in live_goose_names else "DEAD"
        income = casino.goose_income.get(name, 0)
        print(f"- {name} ({status}): Stole {income}")

    print(f"\nCasino Bank: {casino.bank}")

if __name__ == "__main__":
    main()
