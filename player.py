"""
玩家模块
定义玩家基类、职业系统和玩家行为
"""

import random
from item import Item

# 职业配置
CLASSES = {
    'warrior': {
        'name': '战士',
        'description': '高生命值和防御力，近战专家',
        'base_hp': 120,
        'base_attack': 12,
        'base_defense': 8,
        'skills': ['重击', '防御姿态']
    },
    'mage': {
        'name': '法师',
        'description': '高攻击力，擅长远程魔法攻击',
        'base_hp': 70,
        'base_attack': 18,
        'base_defense': 3,
        'skills': ['火球术', '魔力护盾']
    },
    'rogue': {
        'name': '盗贼',
        'description': '均衡属性，高暴击几率',
        'base_hp': 90,
        'base_attack': 14,
        'base_defense': 5,
        'skills': ['背刺', '闪避']
    },
    'paladin': {
        'name': '圣骑士',
        'description': '均衡属性，可自我治疗',
        'base_hp': 100,
        'base_attack': 11,
        'base_defense': 7,
        'skills': ['神圣打击', '治疗术']
    }
}


class Player:
    """玩家类"""
    
    def __init__(self, name, class_type):
        """
        初始化玩家
        name: 玩家名称
        class_type: 职业类型 ('warrior', 'mage', 'rogue', 'paladin')
        """
        self.name = name
        self.class_type = class_type
        self.class_name = CLASSES[class_type]['name']
        
        class_data = CLASSES[class_type]
        self.max_hp = class_data['base_hp']
        self.hp = self.max_hp
        self.attack = class_data['base_attack']
        self.defense = class_data['base_defense']
        self.skills = class_data['skills']
        
        self.level = 1
        self.exp = 0
        self.exp_to_next = 50
        self.gold = 20
        
        self.inventory = []
        self.current_room = (0, 0)
        self.rooms_explored = set()
        self.rooms_explored.add((0, 0))
        
        self.is_alive = True
    
    def gain_exp(self, amount):
        """
        获得经验值
        返回是否升级
        """
        self.exp += amount
        leveled_up = False
        
        while self.exp >= self.exp_to_next:
            self.exp -= self.exp_to_next
            self.level_up()
            leveled_up = True
        
        return leveled_up
    
    def level_up(self):
        """升级，提升属性"""
        self.level += 1
        
        hp_increase = {
            'warrior': 15,
            'mage': 8,
            'rogue': 10,
            'paladin': 12
        }[self.class_type]
        
        attack_increase = {
            'warrior': 2,
            'mage': 4,
            'rogue': 3,
            'paladin': 2
        }[self.class_type]
        
        defense_increase = {
            'warrior': 2,
            'mage': 1,
            'rogue': 1,
            'paladin': 2
        }[self.class_type]
        
        self.max_hp += hp_increase
        self.hp = self.max_hp
        self.attack += attack_increase
        self.defense += defense_increase
        self.exp_to_next = int(self.exp_to_next * 1.5)
    
    def attack_monster(self, monster, skill=None):
        """
        攻击怪物
        返回造成的伤害和描述
        """
        base_damage = self.attack + random.randint(-3, 3)
        is_critical = False
        attack_type = "普通攻击"
        
        if self.class_type == 'rogue' and random.random() < 0.3:
            base_damage = int(base_damage * 1.5)
            is_critical = True
        
        if skill == '重击' and self.class_type == 'warrior':
            base_damage = int(base_damage * 1.3)
            attack_type = "重击"
        elif skill == '火球术' and self.class_type == 'mage':
            base_damage = int(base_damage * 1.4)
            attack_type = "火球术"
        elif skill == '背刺' and self.class_type == 'rogue':
            base_damage = int(base_damage * 1.6)
            attack_type = "背刺"
            is_critical = True
        elif skill == '神圣打击' and self.class_type == 'paladin':
            base_damage = int(base_damage * 1.2)
            self.hp = min(self.max_hp, self.hp + 5)
            attack_type = "神圣打击"
        
        actual_damage = max(1, base_damage - monster.defense // 3)
        monster.take_damage(actual_damage)
        
        critical_text = "【暴击！】" if is_critical else ""
        message = f"{critical_text}你使用 {attack_type} 攻击 {monster.name}，造成 {actual_damage} 点伤害！"
        
        return actual_damage, message
    
    def use_skill(self, skill_name, monster=None):
        """
        使用职业技能
        返回技能效果描述
        """
        if skill_name == '防御姿态' and self.class_type == 'warrior':
            self.defense += 3
            return "你进入防御姿态，防御力临时提升3点！"
        
        elif skill_name == '魔力护盾' and self.class_type == 'mage':
            shield_hp = 15
            self.hp = min(self.max_hp, self.hp + shield_hp)
            return f"你召唤魔力护盾，恢复了 {min(shield_hp, self.max_hp - self.hp)} 点生命值！"
        
        elif skill_name == '闪避' and self.class_type == 'rogue':
            return "你进入闪避状态，下次受到攻击时将完全闪避！"
        
        elif skill_name == '治疗术' and self.class_type == 'paladin':
            heal_amount = 20 + self.level * 2
            actual_heal = min(heal_amount, self.max_hp - self.hp)
            self.hp += actual_heal
            return f"你使用治疗术，恢复了 {actual_heal} 点生命值！"
        
        elif monster:
            return self.attack_monster(monster, skill_name)[1]
        
        return "无法使用该技能。"
    
    def add_item(self, item):
        """添加道具到背包"""
        self.inventory.append(item)
        return f"获得道具：{item.name}"
    
    def use_item(self, index):
        """
        使用背包中的道具
        index: 道具索引（从0开始）
        返回使用结果
        """
        if index < 0 or index >= len(self.inventory):
            return "无效的道具索引！"
        
        item = self.inventory[index]
        
        if item.item_type in ['heal', 'attack', 'defense', 'gold']:
            result = item.use(self)
            self.inventory.pop(index)
            return result
        elif item.item_type == 'key':
            return f"{item.name} 是钥匙，需要在特定地点使用。"
        
        return "该道具无法使用。"
    
    def get_status(self):
        """获取玩家状态字符串"""
        exp_percent = int((self.exp / self.exp_to_next) * 100)
        return (
            f"【{self.name}】{self.class_name} Lv.{self.level}\n"
            f"HP: {self.hp}/{self.max_hp} | ATK: {self.attack} | DEF: {self.defense}\n"
            f"经验: {self.exp}/{self.exp_to_next} ({exp_percent}%) | 金币: {self.gold}"
        )
    
    def to_dict(self):
        """转换为字典用于保存"""
        return {
            'name': self.name,
            'class_type': self.class_type,
            'class_name': self.class_name,
            'max_hp': self.max_hp,
            'hp': self.hp,
            'attack': self.attack,
            'defense': self.defense,
            'skills': self.skills,
            'level': self.level,
            'exp': self.exp,
            'exp_to_next': self.exp_to_next,
            'gold': self.gold,
            'inventory': [item.to_dict() for item in self.inventory],
            'current_room': list(self.current_room),
            'rooms_explored': [list(room) for room in self.rooms_explored],
            'is_alive': self.is_alive
        }
    
    @classmethod
    def from_dict(cls, data):
        """从字典恢复玩家"""
        player = cls(name=data['name'], class_type=data['class_type'])
        
        player.class_name = data['class_name']
        player.max_hp = data['max_hp']
        player.hp = data['hp']
        player.attack = data['attack']
        player.defense = data['defense']
        player.skills = data['skills']
        player.level = data['level']
        player.exp = data['exp']
        player.exp_to_next = data['exp_to_next']
        player.gold = data['gold']
        
        player.inventory = [Item.from_dict(item_data) for item_data in data['inventory']]
        player.current_room = tuple(data['current_room'])
        player.rooms_explored = set(tuple(room) for room in data['rooms_explored'])
        player.is_alive = data['is_alive']
        
        return player
    
    def __str__(self):
        return self.get_status()
