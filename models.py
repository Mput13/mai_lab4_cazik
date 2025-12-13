import random
from config import *

class Entity:
    def __init__(self, name, hp=100, **kwargs):
        super().__init__() 
        self.name = name
        self.hp = hp

    def _kill(self):
        self.hp = 0
        return f"{self.name} is dead"
    
    def do_action(self, casino):
        return f"{self.name} does nothing."

    def __repr__(self):
        return f"<{self.__class__.__name__}: {self.name}>"

class AttackEntity(Entity):
    def __init__(self, attack_power=10, **kwargs):
        super().__init__(**kwargs)
        self.attack_power = attack_power

    def attack(self, target):
        if hasattr(target, 'hp'):
            target.hp -= self.attack_power
        return f"{self.name} attacks {target.name} for {self.attack_power} damage!"

class Goose(Entity):
    def __init__(self, name, honk_volume=1, **kwargs):
        super().__init__(name=name, **kwargs)
        self.honk_volume = honk_volume

    def honk(self, target=None):
        return f"{self.name} honks (vol: {self.honk_volume})"
    
    def do_action(self, casino):
        target = casino.get_random_player()
        if target:
            return casino.process_goose_honk(self, target)
        return f"{self.name} honks alone."

    def __add__(self, other):
        if isinstance(other, Goose):
            return Goose(name=f"{self.name}-{other.name}", 
                         honk_volume=self.honk_volume + other.honk_volume, 
                         hp=max(self.hp, other.hp))
        return NotImplemented

class WarGoose(AttackEntity, Goose):
    def __init__(self, name, hp=100, attack_power=10, honk_volume=5):
        super().__init__(name=name, hp=hp, attack_power=attack_power, honk_volume=honk_volume)

    def do_action(self, casino):
        target = casino.get_random_player()
        if target:
            return casino.process_attack(self, target)
        return f"{self.name} looks for a fight but finds no one."

class HonkGoose(Goose):
    def __init__(self, name, hp=100, honk_volume=5, ability="Scream"):
        super().__init__(name=name, hp=hp, honk_volume=honk_volume)
        self.ability = ability
    
    def mega_honk(self, player):
        if hasattr(player, 'panic_level'):
            boost = PANIC_MEGA_HONK_FACTOR * self.honk_volume
            player.panic_level = min(1.0, player.panic_level + boost)
            return f"{self.name} uses MEGA HONK! {player.name} panic: {player.panic_level:.2f}"
        return f"{self.name} tried to mega honk."

    def do_action(self, casino):
        target = casino.get_random_player()
        if target and random.random() < HONK_GOOSE_MEGA_CHANCE: 
            return casino.process_mega_honk(self, target)
        elif target:
            return casino.process_goose_honk(self, target)
        return f"{self.name} is silent."

class Player(AttackEntity):
    def __init__(self, name, balance=0, hp=100, attack_power=1, panic_level=0.0):
        super().__init__(name=name, hp=hp, attack_power=attack_power)
        self.balance = balance
        self.panic_level = panic_level

    def _bankrupt(self):
        self.balance = 0
        return f"Player {self.name} is bankrupt"
    
    def bet(self, min_bet=10, max_bet=5000):
        if self.balance < min_bet:
            return 0, None
            
        risk_pct = PLAYER_RISK_BASE + (self.panic_level * PLAYER_RISK_FACTOR)
        amount = int(self.balance * risk_pct)
        amount = max(min_bet, min(amount, max_bet))
        
        if self.panic_level > PANIC_THRESHOLD_MEDIUM:
            bet_type = "number" 
        elif self.panic_level > PANIC_THRESHOLD_LOW:
            bet_type = "dozen" 
        else:
            bet_type = "color"
            
        return amount, bet_type

    def do_action(self, casino):
        if self.panic_level > PLAYER_RAGE_THRESHOLD and random.random() < PLAYER_RAGE_CHANCE:
            target = casino.get_random_goose()
            if target:
                return casino.process_player_attack(self, target)

        amount, bet_type = self.bet()
        if amount > 0:
            return casino.process_bet(self, amount, bet_type)
        
        target = casino.get_random_goose()
        if target:
            return casino.process_player_attack(self, target)

        return f"{self.name} skips turn."

class Chip:
    def __init__(self, amount):
        self.amount = amount

    def __add__(self, other):
        if isinstance(other, Chip):
            return Chip(self.amount + other.amount)
        elif isinstance(other, (int, float)):
            return Chip(self.amount + other)
        return NotImplemented
    
    def __radd__(self, other):
        return self.__add__(other)
    
    def __repr__(self):
        return f"Chip({self.amount})"
