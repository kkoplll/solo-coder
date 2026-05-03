"""
地图模块
定义房间类和地图生成逻辑
"""

import random
from item import Item, create_random_item
from monster import Monster, create_monster, create_boss

class Room:
    """房间类"""
    
    ROOM_TYPES = {
        'empty': {'weight': 20, 'description': '空房间'},
        'monster': {'weight': 35, 'description': '怪物房间'},
        'treasure': {'weight': 20, 'description': '宝箱房间'},
        'event': {'weight': 15, 'description': '事件房间'},
        'boss': {'weight': 5, 'description': 'Boss房间'},
        'shop': {'weight': 5, 'description': '商店房间'}
    }
    
    def __init__(self, x, y, room_type=None, difficulty=1):
        """
        初始化房间
        x, y: 房间坐标
        room_type: 房间类型
        difficulty: 难度等级
        """
        self.x = x
        self.y = y
        self.position = (x, y)
        self.difficulty = difficulty
        
        if room_type is None:
            self.room_type = self._random_room_type()
        else:
            self.room_type = room_type
        
        self.monster = None
        self.items = []
        self.event_triggered = False
        self.is_visited = False
        
        self._setup_room()
    
    def _random_room_type(self):
        """根据权重随机选择房间类型"""
        types = list(self.ROOM_TYPES.keys())
        weights = [self.ROOM_TYPES[t]['weight'] for t in types]
        return random.choices(types, weights=weights, k=1)[0]
    
    def _setup_room(self):
        """根据房间类型设置房间内容"""
        if self.room_type == 'monster':
            self.monster = create_monster(self.difficulty)
        
        elif self.room_type == 'treasure':
            num_items = random.randint(1, 3)
            for _ in range(num_items):
                self.items.append(create_random_item())
        
        elif self.room_type == 'boss':
            self.monster = create_boss()
    
    def get_description(self):
        """获取房间描述"""
        desc = f"【坐标 ({self.x}, {self.y})】"
        desc += f"\n房间类型: {self.ROOM_TYPES[self.room_type]['description']}"
        
        if self.room_type == 'monster' and self.monster:
            desc += f"\n{self.monster.get_status()}"
        elif self.room_type == 'boss' and self.monster:
            desc += f"\n⚠️ BOSS: {self.monster.name}"
            desc += f"\n{self.monster.get_status()}"
        elif self.room_type == 'treasure':
            desc += f"\n发现 {len(self.items)} 个宝箱！"
        elif self.room_type == 'shop':
            desc += "\n有一家商店在此营业。"
        elif self.room_type == 'event' and not self.event_triggered:
            desc += "\n这里似乎有什么不寻常..."
        
        return desc
    
    def to_dict(self):
        """转换为字典用于保存"""
        return {
            'x': self.x,
            'y': self.y,
            'room_type': self.room_type,
            'difficulty': self.difficulty,
            'monster': self.monster.to_dict() if self.monster else None,
            'items': [item.to_dict() for item in self.items],
            'event_triggered': self.event_triggered,
            'is_visited': self.is_visited
        }
    
    @classmethod
    def from_dict(cls, data):
        """从字典恢复房间"""
        room = cls(
            x=data['x'],
            y=data['y'],
            room_type=data['room_type'],
            difficulty=data['difficulty']
        )
        
        if data['monster']:
            from monster import Monster
            room.monster = Monster.from_dict(data['monster'])
        
        room.items = [Item.from_dict(item_data) for item_data in data['items']]
        room.event_triggered = data['event_triggered']
        room.is_visited = data['is_visited']
        
        return room
    
    def __str__(self):
        return f"房间({self.x},{self.y}) - {self.room_type}"


class GameMap:
    """游戏地图类"""
    
    def __init__(self, width=5, height=5):
        """
        初始化地图
        width, height: 地图宽高
        """
        self.width = width
        self.height = height
        self.rooms = {}
        self.generate_map()
    
    def generate_map(self):
        """生成随机地图"""
        for y in range(self.height):
            for x in range(self.width):
                difficulty = self._calculate_difficulty(x, y)
                
                if y == self.height - 1 and x == self.width // 2:
                    room_type = 'boss'
                elif y == 0 and x == self.width // 2:
                    room_type = 'shop'
                else:
                    room_type = None
                
                self.rooms[(x, y)] = Room(x, y, room_type, difficulty)
    
    def _calculate_difficulty(self, x, y):
        """根据位置计算难度"""
        base_difficulty = (y // 2) + 1
        x_offset = abs(x - self.width // 2)
        return min(base_difficulty + x_offset, 5)
    
    def get_room(self, x, y):
        """获取指定坐标的房间"""
        return self.rooms.get((x, y))
    
    def get_adjacent_rooms(self, x, y):
        """获取相邻房间的坐标"""
        adjacent = []
        directions = [(0, -1), (0, 1), (-1, 0), (1, 0)]
        
        for dx, dy in directions:
            nx, ny = x + dx, y + dy
            if 0 <= nx < self.width and 0 <= ny < self.height:
                adjacent.append((nx, ny))
        
        return adjacent
    
    def display_map(self, player_pos):
        """显示地图"""
        print("\n" + "=" * 40)
        print("【地图】")
        
        for y in range(self.height):
            row = ""
            for x in range(self.width):
                if (x, y) == player_pos:
                    row += "[*] "
                elif (x, y) in self.rooms and self.rooms[(x, y)].is_visited:
                    room = self.rooms[(x, y)]
                    if room.room_type == 'boss':
                        row += "[B] "
                    elif room.room_type == 'shop':
                        row += "[S] "
                    elif room.room_type == 'monster' and room.monster and room.monster.is_alive:
                        row += "[M] "
                    elif room.room_type == 'treasure':
                        row += "[T] "
                    else:
                        row += "[·] "
                else:
                    row += "[?] "
            print(row)
        
        print("=" * 40)
        print("图例: [*]当前位置 [B]Boss [S]商店 [M]怪物 [T]宝箱 [·]已探索 [?]未探索")
        print()
    
    def to_dict(self):
        """转换为字典用于保存"""
        return {
            'width': self.width,
            'height': self.height,
            'rooms': {f"{x},{y}": room.to_dict() for (x, y), room in self.rooms.items()}
        }
    
    @classmethod
    def from_dict(cls, data):
        """从字典恢复地图"""
        game_map = cls(width=data['width'], height=data['height'])
        game_map.rooms = {}
        
        for pos_key, room_data in data['rooms'].items():
            x, y = map(int, pos_key.split(','))
            game_map.rooms[(x, y)] = Room.from_dict(room_data)
        
        return game_map


# 随机事件定义
RANDOM_EVENTS = [
    {
        "name": "治疗泉水",
        "description": "你发现了一眼泉水，饮下后恢复了生命力。",
        "effect": "heal",
        "value": 30
    },
    {
        "name": "陷阱",
        "description": "你触发了陷阱！损失了一些生命值。",
        "effect": "damage",
        "value": 20
    },
    {
        "name": "宝箱",
        "description": "你发现了隐藏的宝箱！",
        "effect": "item",
        "value": 2
    },
    {
        "name": "神秘商人",
        "description": "一个神秘商人经过，你获得了金币。",
        "effect": "gold",
        "value": 30
    },
    {
        "name": "诅咒",
        "description": "你被黑暗力量诅咒，攻击力暂时下降。",
        "effect": "debuff",
        "value": 2
    },
    {
        "name": "祝福",
        "description": "你感受到了神圣的祝福！",
        "effect": "buff",
        "value": 2
    }
]


def trigger_random_event(player):
    """
    触发随机事件
    返回事件描述
    """
    event = random.choice(RANDOM_EVENTS)
    event_text = f"\n{'='*30}\n【事件】{event['name']}\n{event['description']}\n"
    
    if event['effect'] == 'heal':
        healed = min(event['value'], player.max_hp - player.hp)
        player.hp += healed
        event_text += f"你恢复了 {healed} 点生命值！\n"
    
    elif event['effect'] == 'damage':
        actual_damage = max(1, event['value'] - player.defense // 2)
        player.hp -= actual_damage
        event_text += f"你受到了 {actual_damage} 点伤害！\n"
    
    elif event['effect'] == 'item':
        for _ in range(event['value']):
            item = create_random_item()
            player.inventory.append(item)
            event_text += f"获得了 {item.name}！\n"
    
    elif event['effect'] == 'gold':
        player.gold += event['value']
        event_text += f"获得了 {event['value']} 金币！\n"
    
    elif event['effect'] == 'debuff':
        player.attack -= event['value']
        event_text += f"攻击力永久降低 {event['value']} 点！\n"
    
    elif event['effect'] == 'buff':
        player.attack += event['value']
        event_text += f"攻击力永久提升 {event['value']} 点！\n"
    
    event_text += '=' * 30 + "\n"
    return event_text
