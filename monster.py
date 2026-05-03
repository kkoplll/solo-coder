"""
怪物模块
定义怪物基类、怪物模板和战斗逻辑
"""

import random

class Monster:
    """怪物类"""
    
    def __init__(self, name, hp, max_hp, attack, defense, exp, gold, description=""):
        """
        初始化怪物
        name: 怪物名称
        hp: 当前生命值
        max_hp: 最大生命值
        attack: 攻击力
        defense: 防御力
        exp: 击败获得经验值
        gold: 击败获得金币
        description: 怪物描述
        """
        self.name = name
        self.hp = hp
        self.max_hp = max_hp
        self.attack = attack
        self.defense = defense
        self.exp = exp
        self.gold = gold
        self.description = description
        self.is_alive = True
    
    def take_damage(self, damage):
        """
        怪物受到伤害
        返回实际造成的伤害
        """
        actual_damage = max(1, damage - self.defense // 3)
        self.hp -= actual_damage
        
        if self.hp <= 0:
            self.hp = 0
            self.is_alive = False
        
        return actual_damage
    
    def attack_player(self, player):
        """
        怪物攻击玩家
        返回造成的伤害和描述
        """
        base_damage = self.attack + random.randint(-2, 2)
        actual_damage = max(1, base_damage - player.defense // 3)
        player.hp -= actual_damage
        
        attack_messages = [
            f"{self.name} 向你发起猛烈攻击！",
            f"{self.name} 发出咆哮，扑了过来！",
            f"{self.name} 挥动利爪攻击你！",
        ]
        
        message = random.choice(attack_messages)
        return actual_damage, f"{message} 造成 {actual_damage} 点伤害！"
    
    def get_status(self):
        """获取怪物状态字符串"""
        return f"{self.name} - HP: {self.hp}/{self.max_hp} | ATK: {self.attack} | DEF: {self.defense}"
    
    def to_dict(self):
        """转换为字典用于保存"""
        return {
            'name': self.name,
            'hp': self.hp,
            'max_hp': self.max_hp,
            'attack': self.attack,
            'defense': self.defense,
            'exp': self.exp,
            'gold': self.gold,
            'description': self.description,
            'is_alive': self.is_alive
        }
    
    @classmethod
    def from_dict(cls, data):
        """从字典恢复怪物"""
        monster = cls(
            name=data['name'],
            hp=data['hp'],
            max_hp=data['max_hp'],
            attack=data['attack'],
            defense=data['defense'],
            exp=data['exp'],
            gold=data['gold'],
            description=data.get('description', '')
        )
        monster.is_alive = data.get('is_alive', True)
        return monster
    
    def __str__(self):
        return f"【{self.name}】{self.description}"


# 怪物模板库
MONSTER_TEMPLATES = [
    {
        "name": "史莱姆",
        "max_hp": 25,
        "attack": 5,
        "defense": 2,
        "exp": 10,
        "gold": 5,
        "description": "一只黏糊糊的绿色生物",
        "difficulty": 1
    },
    {
        "name": "哥布林",
        "max_hp": 35,
        "attack": 8,
        "defense": 3,
        "exp": 15,
        "gold": 10,
        "description": "矮小但凶猛的绿皮生物",
        "difficulty": 1
    },
    {
        "name": "骷髅战士",
        "max_hp": 50,
        "attack": 12,
        "defense": 5,
        "exp": 25,
        "gold": 15,
        "description": "复活的亡灵战士",
        "difficulty": 2
    },
    {
        "name": "狼人",
        "max_hp": 60,
        "attack": 15,
        "defense": 6,
        "exp": 35,
        "gold": 20,
        "description": "在月圆之夜变身的野兽",
        "difficulty": 2
    },
    {
        "name": "暗影法师",
        "max_hp": 45,
        "attack": 18,
        "defense": 4,
        "exp": 40,
        "gold": 25,
        "description": "精通黑暗魔法的法师",
        "difficulty": 3
    },
    {
        "name": "石像鬼",
        "max_hp": 80,
        "attack": 14,
        "defense": 12,
        "exp": 45,
        "gold": 30,
        "description": "坚硬如石的守护者",
        "difficulty": 3
    },
    {
        "name": "巨龙幼崽",
        "max_hp": 100,
        "attack": 20,
        "defense": 10,
        "exp": 60,
        "gold": 50,
        "description": "虽然年幼但已极具威胁",
        "difficulty": 4
    },
]

BOSS_TEMPLATES = [
    {
        "name": "地下城领主",
        "max_hp": 200,
        "attack": 25,
        "defense": 15,
        "exp": 150,
        "gold": 200,
        "description": "这座地下城的最终统治者",
        "difficulty": 5
    },
]


def create_monster(difficulty=1):
    """
    根据难度等级随机生成怪物
    difficulty: 1-5，难度越高怪物越强
    """
    suitable_templates = [
        t for t in MONSTER_TEMPLATES 
        if t['difficulty'] <= difficulty
    ]
    
    if not suitable_templates:
        suitable_templates = MONSTER_TEMPLATES
    
    template = random.choice(suitable_templates)
    
    multiplier = 1 + (difficulty - 1) * 0.2
    
    return Monster(
        name=template['name'],
        hp=int(template['max_hp'] * multiplier),
        max_hp=int(template['max_hp'] * multiplier),
        attack=int(template['attack'] * multiplier),
        defense=int(template['defense'] * multiplier),
        exp=int(template['exp'] * multiplier),
        gold=int(template['gold'] * multiplier),
        description=template['description']
    )


def create_boss():
    """生成 Boss 怪物"""
    template = random.choice(BOSS_TEMPLATES)
    return Monster(
        name=template['name'],
        hp=template['max_hp'],
        max_hp=template['max_hp'],
        attack=template['attack'],
        defense=template['defense'],
        exp=template['exp'],
        gold=template['gold'],
        description=template['description']
    )
