import random
from config import *
from models import Player, Goose, WarGoose, HonkGoose, Chip
from containers import CasinoBalance, PlayerCollection, GooseCollection

class Casino:
    def __init__(self):
        self.players = PlayerCollection()
        self.gooses = GooseCollection()
        self.balances = CasinoBalance()
        self.goose_income = CasinoBalance() 
        self.bank = CASINO_START_BANK

    def register_player(self, player):
        self.players.append(player)
        self.balances[player.name] = player.balance
        player.balance = self.balances[player.name]
        print(f"[REGISTER] Player {player.name} joined with {player.balance} chips.")

    def register_goose(self, goose):
        self.gooses.append(goose)
        self.goose_income[goose.name] = 0
        print(f"[REGISTER] Goose {goose.name} joined.")

    def get_random_player(self):
        if not self.players:
            return None
        return random.choice(self.players)

    def get_random_goose(self):
        if not self.gooses:
            return None
        return random.choice(self.gooses)

    def _update_balance(self, player, delta):
        if player.name in self.balances:
            self.balances[player.name] += delta
            player.balance = self.balances[player.name]

    def process_bet(self, player, amount, bet_type):
        if amount > player.balance: 
            amount = player.balance
 
        self._update_balance(player, -amount)
        self.bank += amount
        
        win = False
        coeff = 0
        if bet_type == "color":
            win = random.random() < ROULETTE_COLOR_WIN_CHANCE
            coeff = ROULETTE_COLOR_PAYOUT
        elif bet_type == "dozen":
            win = random.random() < ROULETTE_DOZEN_WIN_CHANCE
            coeff = ROULETTE_DOZEN_PAYOUT
        elif bet_type == "number":
            win = random.random() < ROULETTE_NUMBER_WIN_CHANCE
            coeff = ROULETTE_NUMBER_PAYOUT
            
        if win:
            winnings = amount * coeff
            self._update_balance(player, winnings)
            self.bank -= winnings
            player.panic_level = max(0.0, player.panic_level - PANIC_WIN_REDUCTION)
            return f"BET: {player.name} WON {winnings} (Bet: {bet_type})"
        else:
            player.panic_level = min(1.0, player.panic_level + PANIC_LOSS_INCREASE)
            return f"BET: {player.name} LOST {amount} (Bet: {bet_type})"

    def process_goose_honk(self, goose, target):
        steal_amount = goose.honk_volume * GOOSE_STEAL_FACTOR
        steal_amount = min(steal_amount, target.balance)
        
        if steal_amount > 0:
            self._update_balance(target, -steal_amount)
            current_income = self.goose_income.get(goose.name, 0)
            self.goose_income[goose.name] = current_income + steal_amount
            
            target.panic_level = min(1.0, target.panic_level + PANIC_HONK_INCREASE)
            return f"ACTION: {goose.name} stole {steal_amount} from {target.name}!"
        return f"ACTION: {goose.name} honked at {target.name}."

    def process_mega_honk(self, goose, target):
        msg = goose.mega_honk(target)
        steal = goose.honk_volume * GOOSE_MEGA_STEAL_FACTOR
        if target.balance >= steal:
            self._update_balance(target, -steal)
            current_income = self.goose_income.get(goose.name, 0)
            self.goose_income[goose.name] = current_income + steal
            msg += f" And stole {steal}."
        return f"ACTION: {msg}"

    def process_attack(self, goose, target):
        msg = goose.attack(target)
        target.panic_level = min(1.0, target.panic_level + PANIC_ATTACK_INCREASE)
        return f"ATTACK: {msg}"

    def process_player_attack(self, player, goose):
        msg = player.attack(goose)
        player.panic_level = max(0.0, player.panic_level - PANIC_ATTACK_REDUCTION)
        return f"RAGE ATTACK: {msg}"

    def step(self):
        if self.bank <= 0:
            return ["EVENT: CASINO WENT BANKRUPT! GAME OVER!"]

        entities = list(self.players) + list(self.gooses)
        random.shuffle(entities)
        
        logs = []
        
        if len(self.gooses) >= 2 and random.random() < GOOSE_MERGE_CHANCE:
            g1, g2 = random.sample(list(self.gooses), 2)
            if type(g1) == Goose and type(g2) == Goose:
                new_goose = g1 + g2
                self.gooses.remove(g1)
                self.gooses.remove(g2)
                self.register_goose(new_goose)
                logs.append(f"EVENT: {g1.name} and {g2.name} merged into {new_goose.name}!")

        for entity in entities:
            if entity.hp <= 0: continue
            
            if isinstance(entity, Player) and entity.balance <= 0 and entity not in self.players: 
                 continue
            
            if isinstance(entity, Goose) and entity not in self.gooses: continue
            if isinstance(entity, Player) and entity not in self.players: continue

            res = entity.do_action(self)
            logs.append(res)
            
            if self.bank <= 0:
                logs.append("EVENT: CASINO WENT BANKRUPT DURING TURN!")
                break
            
        logs.extend(self._cleanup())
        
        return logs

    def _cleanup(self):
        eliminated_logs = []
        
        to_remove_players = []
        for p in self.players:
            if p.hp <= 0:
                to_remove_players.append((p, "DIED"))
            elif p.balance <= 0:
                to_remove_players.append((p, "WENT BANKRUPT"))
                
        for p, reason in to_remove_players:
            if p in self.players:
                self.players.remove(p)
                eliminated_logs.append(f"ELIMINATION: Player {p.name} {reason}!")

        to_remove_gooses = []
        for g in self.gooses:
            if g.hp <= 0:
                to_remove_gooses.append(g)

        for g in to_remove_gooses:
            if g in self.gooses:
                self.gooses.remove(g)
                eliminated_logs.append(f"ELIMINATION: Goose {g.name} KILLED by angry players!")
                
        return eliminated_logs
