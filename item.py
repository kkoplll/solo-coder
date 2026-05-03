"""
道具模块
定义道具基类和各种类型的道具
"""

import random

class Item:
    """道具基类"""
    
    def __init__(self, name, item_type, description, value=0):
        """
        初始化道具
        name: 道具名称
        item_type: 道具类型 (heal, attack, defense, key, gold)
        description: 道具描述
        value: 效果值
        """
        self.name = name
        self.item_type = item_type
        self.description = description
        self.value = value
    
    def use(self, player):
        """使用道具，返回效果信息"""
        if self.item_type == 'heal':
            healed = min(self.value, player.max_hp - player.hp)
            player.hp += healed
            return f"使用了 {self.name}，恢复了 {healed} 点生命值！"
        
        elif self.item_type == 'attack':
            player.attack += self.value
            return f"使用了 {self.name}，攻击力永久增加 {self.value} 点！"
        
        elif self.item_type == 'defense':
            player.defense += self.value
            return f"使用了 {self.name}，防御力永久增加 {self.value} 点！"
        
        elif self.item_type == 'gold':
            player.gold += self.value
            return f"获得了 {self.value} 金币！"
        
        return f"{self.name} 无法直接使用。"
    
    def to_dict(self):
        """转换为字典用于保存"""
        return {
            'name': self.name,
            'item_type': self.item_type,
            'description': self.description,
            'value': self.value
        }
    
    @classmethod
    def from_dict(cls, data):
        """从字典恢复道具"""
        return cls(
            name=data['name'],
            item_type=data['item_type'],
            description=data['description'],
            value=data['value']
        )
    
    def __str__(self):
        return f"【{self.name}】{self.description}"


def create_random_item():
    """随机生成一个道具"""
    item_templates = [
        {"name": "小型治疗药水", "item_type": "heal", "description": "恢复30点生命值", "value": 30},
        {"name": "中型治疗药水", "item_type": "heal", "description": "恢复60点生命值", "value": 60},
        {"name": "大型治疗药水", "item_type": "heal", "description": "恢复100点生命值", "value": 100},
        {"name": "力量药剂", "item_type": "attack", "description": "永久增加3点攻击力", "value": 3},
        {"name": "护盾药剂", "item_type": "defense", "description": "永久增加2点防御力", "value": 2},
        {"name": "金币袋", "item_type": "gold", "description": "一袋金币", "value": random.randint(20, 50)},
    ]
    
    weights = [35, 20, 10, 10, 10, 15]
    template = random.choices(item_templates, weights=weights, k=1)[0]
    
    return Item(
        name=template['name'],
        item_type=template['item_type'],
        description=template['description'],
        value=template['value']
    )
