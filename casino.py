import random
from models import Player, Goose, WarGoose, HonkGoose, Chip
from collections import CasinoBalance, PlayerCollection, GooseCollection

class Casino:
    def __init__(self):
        self.players = PlayerCollection()
        self.gooses = GooseCollection()
        self.balances = CasinoBalance()
        self.goose_income = CasinoBalance() # Доходы гусей тоже храним в CasinoBalance (или аналогичном)
        self.bank = 100000

    def register_player(self, player):
        self.players.append(player)
        self.balances[player.name] = player.balance
        player.balance = self.balances[player.name] # Sync
        print(f"[REGISTER] Player {player.name} joined with {player.balance} chips.")

    def register_goose(self, goose):
        self.gooses.append(goose)
        self.goose_income[goose.name] = 0
        print(f"[REGISTER] Goose {goose.name} joined.")

    def get_random_player(self):
        if not self.players:
            return None
        return random.choice(self.players)

    def _update_balance(self, player, delta):
        """Единая точка изменения баланса для логов"""
        if player.name in self.balances:
            # Обновляем словарь (вызовет __setitem__ с логом)
            self.balances[player.name] += delta
            # Синхронизируем объект
            player.balance = self.balances[player.name]

    def process_bet(self, player, amount, bet_type):
        if amount > player.balance: 
            amount = player.balance # Safety check

        self._update_balance(player, -amount)
        self.bank += amount
        
        # Логика рулетки
        win = False
        coeff = 0
        if bet_type == "color":
            win = random.random() < 0.48
            coeff = 2
        elif bet_type == "dozen":
            win = random.random() < 0.32
            coeff = 3
        elif bet_type == "number":
            win = random.random() < 0.027
            coeff = 35
            
        if win:
            winnings = amount * coeff
            self._update_balance(player, winnings)
            self.bank -= winnings
            player.panic_level = max(0.0, player.panic_level - 0.15)
            return f"BET: {player.name} WON {winnings} (Bet: {bet_type})"
        else:
            player.panic_level = min(1.0, player.panic_level + 0.05)
            return f"BET: {player.name} LOST {amount} (Bet: {bet_type})"

    def process_goose_honk(self, goose, target):
        # Кража денег
        steal_amount = goose.honk_volume * 5
        steal_amount = min(steal_amount, target.balance)
        
        if steal_amount > 0:
            self._update_balance(target, -steal_amount)
            # Доход гуся тоже можно писать в лог, но это отдельный словарь
            current_income = self.goose_income.get(goose.name, 0)
            self.goose_income[goose.name] = current_income + steal_amount
            
            target.panic_level = min(1.0, target.panic_level + 0.05)
            return f"ACTION: {goose.name} stole {steal_amount} from {target.name}!"
        return f"ACTION: {goose.name} honked at {target.name} (no money to steal)."

    def process_mega_honk(self, goose, target):
        # Сначала вызываем эффект класса (паника)
        msg = goose.mega_honk(target)
        
        # Дополнительно крадем немного
        steal = goose.honk_volume * 2
        if target.balance >= steal:
            self._update_balance(target, -steal)
            current_income = self.goose_income.get(goose.name, 0)
            self.goose_income[goose.name] = current_income + steal
            msg += f" And stole {steal}."
            
        return f"ACTION: {msg}"

    def process_attack(self, goose, target):
        # Атака бьет по HP
        msg = goose.attack(target)
        target.panic_level = min(1.0, target.panic_level + 0.2)
        return f"ATTACK: {msg}"

    def step(self):
        # Формируем случайную очередь
        entities = list(self.players) + list(self.gooses)
        random.shuffle(entities)
        
        logs = []
        
        # Возможное случайное событие: Слияние гусей (редко)
        if len(self.gooses) >= 2 and random.random() < 0.05:
            g1, g2 = random.sample(list(self.gooses), 2)
            # Если оба обычные гуси (для простоты)
            if type(g1) == Goose and type(g2) == Goose:
                new_goose = g1 + g2
                self.gooses.remove(g1)
                self.gooses.remove(g2)
                self.register_goose(new_goose)
                logs.append(f"EVENT: {g1.name} and {g2.name} merged into {new_goose.name}!")

        for entity in entities:
            # Пропускаем мертвых/банкротов, если они еще в списке
            if entity.hp <= 0: continue
            if isinstance(entity, Player) and entity.balance <= 0: continue
            
            # Если гусь был удален из-за слияния, пропускаем
            if isinstance(entity, Goose) and entity not in self.gooses: continue

            res = entity.do_action(self)
            logs.append(res)
            
        # Удаляем выбывших
        eliminated = self._cleanup()
        logs.extend(eliminated)
        
        return logs

    def _cleanup(self):
        eliminated_logs = []
        # Находим кандидатов на удаление
        to_remove = []
        for p in self.players:
            if p.hp <= 0:
                to_remove.append((p, "DIED"))
            elif p.balance <= 0:
                to_remove.append((p, "WENT BANKRUPT"))
                
        for p, reason in to_remove:
            if p in self.players:
                self.players.remove(p)
                # Удаляем из балансов, чтобы не висело (опционально)
                # del self.balances[p.name] 
                eliminated_logs.append(f"ELIMINATION: Player {p.name} {reason}!")
                
        return eliminated_logs

