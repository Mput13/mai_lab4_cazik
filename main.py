import time
import random
from casino import Casino
from models import Player, Goose, WarGoose, HonkGoose

def main():
    random.seed(42)
    
    casino = Casino()

    print("\n--- REGISTRATION PHASE ---")
    
    players_data = [
        ("Lidik", 500, 100, 0.0),
        ("Mellstroy", 300, 100, 0.2),
        ("Kostya", 1000, 100, 0.0),
        ("Misha", 1000000, 200, 0.0), 
        ("Aboba", 600, 100, 0.1)
    ]

    for name, bal, hp, panic in players_data:
        p = Player(name, balance=bal, hp=hp, panic_level=panic)
        casino.register_player(p)

    gooses = [
        Goose("Dumbass", honk_volume=5),
        Goose("Bozo", honk_volume=3),
        WarGoose("Terminator", attack_power=15, honk_volume=10),
        WarGoose("Rambo", attack_power=20, honk_volume=8),
        HonkGoose("Ublyudok", honk_volume=12),
        HonkGoose("BOB", honk_volume=15)
    ]

    for g in gooses:
        casino.register_goose(g)

    print("\n--- SIMULATION START ---")
    step = 1
    max_steps = 50

    while step <= max_steps and casino.players:
        print(f"\n=== STEP {step} ===")
        logs = casino.step()
        
        for log in logs:
            print(log)

        if not casino.players:
            break
            
        step += 1
        time.sleep(0.1) 

    print("\n--- GAME OVER ---")
    print(f"Total Steps: {step - 1}")
    
    if casino.players:
        print("\nWINNERS (Survivors):")
        for p in casino.players:
            print(f"- {p.name}: Balance={p.balance}, HP={p.hp}, Panic={p.panic_level:.2f}")
    else:
        print("\nCASINO WINS! All players eliminated.")

    print("\nGOOSE STATS (Income):")
    for name, income in casino.goose_income.items():
        print(f"- {name}: Stole {income}")

    print(f"\nCasino Bank: {casino.bank}")

if __name__ == "__main__":
    main()

