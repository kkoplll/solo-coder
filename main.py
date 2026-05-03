"""
文字冒险游戏 - 主程序
游戏入口和 CLI 交互逻辑
"""

import os
import sys
from player import Player, CLASSES
from map import GameMap, Room, trigger_random_event
from save_load import SaveLoadManager
from monster import Monster
from item import Item, create_random_item


class Game:
    """游戏主类"""
    
    def __init__(self):
        self.player = None
        self.game_map = None
        self.save_manager = SaveLoadManager()
        self.current_room = None
        self.game_over = False
        self.in_combat = False
        self.current_monster = None
    
    def clear_screen(self):
        """清屏"""
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def print_separator(self):
        """打印分隔符"""
        print("\n" + "=" * 40 + "\n")
    
    def print_title(self):
        """打印标题"""
        self.clear_screen()
        print("""
╔═══════════════════════════════════════════╗
║         🗡️  地牢探险者  🗡️                  ║
║         Dungeon Adventurer                ║
╚═══════════════════════════════════════════╝
        """)
    
    def create_character(self):
        """创建角色"""
        self.print_title()
        print("【创建角色】\n")
        
        name = input("请输入你的名字: ").strip()
        while not name:
            print("名字不能为空！")
            name = input("请输入你的名字: ").strip()
        
        print("\n请选择职业:")
        print("-" * 30)
        
        for i, (key, value) in enumerate(CLASSES.items(), 1):
            print(f"  {i}. {value['name']}")
            print(f"     {value['description']}")
            print(f"     HP:{value['base_hp']} ATK:{value['base_attack']} DEF:{value['base_defense']}")
            print()
        
        class_choice = input("请输入职业编号 (1-4): ").strip()
        
        class_keys = list(CLASSES.keys())
        class_index = int(class_choice) - 1 if class_choice.isdigit() and 1 <= int(class_choice) <= 4 else 0
        
        class_type = class_keys[class_index]
        
        self.player = Player(name, class_type)
        self.game_map = GameMap(width=5, height=5)
        self.current_room = (0, 0)
        self.player.current_room = self.current_room
        
        current_room_obj = self.game_map.get_room(0, 0)
        if current_room_obj:
            current_room_obj.is_visited = True
        
        self.print_separator()
        print(f"角色创建成功！\n")
        print(self.player.get_status())
        print(f"\n欢迎来到地牢探险，{name}！")
        input("\n按回车键开始游戏...")
    
    def show_main_menu(self):
        """显示主菜单"""
        self.print_title()
        print("【主菜单】\n")
        print("  1. 开始新游戏")
        print("  2. 继续游戏")
        print("  3. 查看存档")
        print("  4. 退出游戏")
        print()
        
        choice = input("请选择: ").strip()
        return choice
    
    def load_game_menu(self):
        """加载游戏菜单"""
        saves = self.save_manager.list_saves()
        
        if not saves:
            print("\n没有找到存档。")
            input("按回车键返回...")
            return False
        
        print("\n【存档列表】\n")
        for i, save in enumerate(saves, 1):
            print(f"  {i}. {save['player_name']} - Lv.{save['player_level']} {save['player_class']}")
            print(f"     位置: {save['current_room']}")
            print(f"     保存时间: {save['saved_at']}")
            print()
        
        print("  0. 返回")
        print()
        
        choice = input("请选择存档: ").strip()
        
        if choice == '0':
            return False
        
        if choice.isdigit() and 1 <= int(choice) <= len(saves):
            slot_name = saves[int(choice) - 1]['slot_name']
            success, player, game_map, current_room, message = self.save_manager.load_game(slot_name)
            
            if success:
                self.player = player
                self.game_map = game_map
                self.current_room = current_room
                print(f"\n{message}")
                input("按回车键继续...")
                return True
            else:
                print(f"\n{message}")
                input("按回车键返回...")
                return False
        
        return False
    
    def show_room_info(self):
        """显示当前房间信息"""
        room = self.game_map.get_room(self.current_room[0], self.current_room[1])
        
        if not room:
            print("无法获取房间信息！")
            return
        
        self.print_separator()
        print(room.get_description())
        
        adjacent = self.game_map.get_adjacent_rooms(self.current_room[0], self.current_room[1])
        print(f"\n可移动方向: ", end="")
        direction_names = []
        for dx, dy in adjacent:
            if dy < self.current_room[1]:
                direction_names.append("上")
            elif dy > self.current_room[1]:
                direction_names.append("下")
            if dx < self.current_room[0]:
                direction_names.append("左")
            elif dx > self.current_room[0]:
                direction_names.append("右")
        print(", ".join(direction_names) if direction_names else "无")
    
    def move_player(self, direction):
        """
        移动玩家
        direction: 'up', 'down', 'left', 'right'
        """
        dx, dy = 0, 0
        
        if direction == 'up':
            dy = -1
        elif direction == 'down':
            dy = 1
        elif direction == 'left':
            dx = -1
        elif direction == 'right':
            dx = 1
        
        new_x = self.current_room[0] + dx
        new_y = self.current_room[1] + dy
        
        if (new_x, new_y) not in self.game_map.rooms:
            return False, "无法向那个方向移动！"
        
        self.current_room = (new_x, new_y)
        self.player.current_room = self.current_room
        
        room = self.game_map.get_room(new_x, new_y)
        room.is_visited = True
        self.player.rooms_explored.add((new_x, new_y))
        
        return True, f"你移动到了 ({new_x}, {new_y})"
    
    def enter_room(self):
        """进入房间后的事件处理"""
        room = self.game_map.get_room(self.current_room[0], self.current_room[1])
        
        if not room:
            return ""
        
        event_text = ""
        
        if room.room_type == 'event' and not room.event_triggered:
            event_text = trigger_random_event(self.player)
            room.event_triggered = True
            if self.player.hp <= 0:
                self.game_over = True
                event_text += "\n你死了... 游戏结束。"
        
        elif room.room_type == 'monster' and room.monster and room.monster.is_alive:
            self.in_combat = True
            self.current_monster = room.monster
            event_text += f"\n你遭遇了 {room.monster.name}！"
            event_text += f"\n{room.monster.get_status()}"
        
        elif room.room_type == 'boss' and room.monster and room.monster.is_alive:
            self.in_combat = True
            self.current_monster = room.monster
            event_text += f"\n⚠️ 你遭遇了BOSS: {room.monster.name}！"
            event_text += f"\n{room.monster.get_status()}"
        
        elif room.room_type == 'shop':
            event_text += "\n欢迎来到商店！"
        
        return event_text
    
    def combat_action(self):
        """战斗行动"""
        if not self.current_monster or not self.current_monster.is_alive:
            self.in_combat = False
            self.current_monster = None
            return ""
        
        print("\n【战斗】")
        print(f"敌人: {self.current_monster.name} - HP: {self.current_monster.hp}/{self.current_monster.max_hp}")
        print(f"你的HP: {self.player.hp}/{self.player.max_hp}")
        print()
        print("  1. 普通攻击")
        
        if self.player.skills:
            for i, skill in enumerate(self.player.skills, 2):
                print(f"  {i}. 使用 {skill}")
        
        print(f"  {len(self.player.skills) + 2}. 使用道具")
        print(f"  {len(self.player.skills) + 3}. 逃跑")
        print()
        
        choice = input("选择行动: ").strip()
        
        result = ""
        
        if choice == '1':
            damage, msg = self.player.attack_monster(self.current_monster)
            result = msg + "\n"
        
        elif choice.isdigit():
            skill_index = int(choice) - 2
            if 0 <= skill_index < len(self.player.skills):
                skill_name = self.player.skills[skill_index]
                result = self.player.use_skill(skill_name, self.current_monster) + "\n"
            else:
                item_index = int(choice) - len(self.player.skills) - 2
                if item_index == 0 and self.player.inventory:
                    return self.use_item_menu()
                elif item_index == 1:
                    return self.flee()
        
        if self.current_monster.is_alive:
            damage, msg = self.current_monster.attack_player(self.player)
            result += msg + "\n"
            
            if self.player.hp <= 0:
                self.player.hp = 0
                self.player.is_alive = False
                self.game_over = True
                result += "\n你被击败了... 游戏结束。"
        
        if self.current_monster and not self.current_monster.is_alive:
            result += f"\n🎉 你击败了 {self.current_monster.name}！\n"
            result += f"获得经验: {self.current_monster.exp}\n"
            result += f"获得金币: {self.current_monster.gold}\n"
            
            if self.player.gain_exp(self.current_monster.exp):
                result += f"\n🎊 升级了！现在是 Lv.{self.player.level}！\n"
            
            self.player.gold += self.current_monster.gold
            
            if hasattr(self.current_monster, 'is_boss') and self.current_monster.is_boss:
                result += "\n🏆 恭喜你击败了Boss！游戏通关！\n"
                self.game_over = True
            
            self.in_combat = False
            self.current_monster = None
        
        return result
    
    def flee(self):
        """尝试逃跑"""
        import random
        if random.random() < 0.6:
            directions = ['up', 'down', 'left', 'right']
            direction = random.choice(directions)
            success, msg = self.move_player(direction)
            if success:
                self.in_combat = False
                self.current_monster = None
                return f"你成功逃跑了！{msg}"
            else:
                return "逃跑失败！"
        else:
            damage, msg = self.current_monster.attack_player(self.player)
            result = "逃跑失败！" + msg + "\n"
            if self.player.hp <= 0:
                self.game_over = True
                result += "你死了... 游戏结束。"
            return result
    
    def use_item_menu(self):
        """使用道具菜单"""
        if not self.player.inventory:
            return "背包是空的！\n"
        
        print("\n【背包】")
        for i, item in enumerate(self.player.inventory, 1):
            print(f"  {i}. {item.name} - {item.description}")
        print("  0. 返回")
        print()
        
        choice = input("选择道具: ").strip()
        
        if choice == '0':
            return ""
        
        if choice.isdigit():
            index = int(choice) - 1
            if 0 <= index < len(self.player.inventory):
                result = self.player.use_item(index) + "\n"
                return result
        
        return "无效选择！\n"
    
    def treasure_room_action(self):
        """宝箱房间行动"""
        room = self.game_map.get_room(self.current_room[0], self.current_room[1])
        
        if not room or room.room_type != 'treasure' or not room.items:
            return "这里没有宝箱。"
        
        print("\n【宝箱】")
        print("你打开了宝箱，获得了以下物品：")
        
        for item in room.items:
            self.player.inventory.append(item)
            print(f"  + {item.name}")
        
        room.items = []
        
        return "\n物品已放入背包。"
    
    def shop_action(self):
        """商店行动"""
        print("\n【商店】")
        print(f"你的金币: {self.player.gold}")
        print()
        print("欢迎光临！请选择商品：\n")
        
        shop_items = [
            Item("小型治疗药水", "heal", "恢复30点HP", 30),
            Item("中型治疗药水", "heal", "恢复60点HP", 60),
            Item("力量戒指", "attack", "永久+2攻击", 2),
            Item("防御护符", "defense", "永久+2防御", 2),
        ]
        
        for i, item in enumerate(shop_items, 1):
            print(f"  {i}. {item.name} - {item.description} [{item.value}金币]")
        
        print("  0. 离开商店")
        print()
        
        choice = input("选择购买的物品: ").strip()
        
        if choice == '0':
            return "你离开了商店。"
        
        if choice.isdigit() and 1 <= int(choice) <= len(shop_items):
            selected_item = shop_items[int(choice) - 1]
            
            if self.player.gold >= selected_item.value:
                self.player.gold -= selected_item.value
                self.player.inventory.append(selected_item)
                return f"你购买了 {selected_item.name}！"
            else:
                return "金币不足！"
        
        return "无效选择。"
    
    def show_player_status(self):
        """显示玩家状态"""
        self.print_separator()
        print("【角色状态】\n")
        print(self.player.get_status())
        print("\n背包道具:")
        if self.player.inventory:
            for item in self.player.inventory:
                print(f"  - {item.name}: {item.description}")
        else:
            print("  空")
    
    def save_game_menu(self):
        """保存游戏菜单"""
        print("\n【保存游戏】")
        print("请输入存档名称（或直接回车使用快速保存）: ", end="")
        
        slot_name = input().strip()
        
        if not slot_name:
            slot_name = "quick_save"
        
        game_state = {
            'player': self.player,
            'game_map': self.game_map,
            'current_room': self.current_room
        }
        
        success, message = self.save_manager.save_game(slot_name, game_state)
        return message
    
    def show_help(self):
        """显示帮助信息"""
        help_text = """
【游戏操作指南】

探索模式:
  - 移动: 输入 上/下/左/右 或 w/a/s/d
  - 查看地图: 输入 地图
  - 查看状态: 输入 状态
  - 使用道具: 输入 背包
  - 打开宝箱: 输入 宝箱
  - 进入商店: 输入 商店
  - 保存游戏: 输入 保存
  - 帮助: 输入 帮助

战斗模式:
  - 普通攻击: 输入 1
  - 使用技能: 输入对应编号
  - 使用道具: 输入对应编号
  - 逃跑: 输入逃跑
"""
        return help_text
    
    def game_loop(self):
        """游戏主循环"""
        while not self.game_over:
            self.clear_screen()
            self.game_map.display_map(self.current_room)
            
            if self.in_combat:
                print(self.combat_action())
                if self.game_over:
                    break
                input("\n按回车键继续...")
                continue
            
            self.show_room_info()
            
            print("\n" + "-" * 30)
            print("请输入指令 (输入 '帮助' 查看所有指令): ", end="")
            action = input().strip().lower()
            
            result = ""
            
            if action in ['上', 'w']:
                success, msg = self.move_player('up')
                result = msg
            elif action in ['下', 's']:
                success, msg = self.move_player('down')
                result = msg
            elif action in ['左', 'a']:
                success, msg = self.move_player('left')
                result = msg
            elif action in ['右', 'd']:
                success, msg = self.move_player('right')
                result = msg
            elif action == '地图':
                self.game_map.display_map(self.current_room)
                input("\n按回车键继续...")
                continue
            elif action == '状态':
                self.show_player_status()
                input("\n按回车键继续...")
                continue
            elif action == '背包':
                result = self.use_item_menu()
            elif action == '宝箱':
                result = self.treasure_room_action()
            elif action == '商店':
                room = self.game_map.get_room(self.current_room[0], self.current_room[1])
                if room and room.room_type == 'shop':
                    result = self.shop_action()
                else:
                    result = "这里没有商店。"
            elif action == '保存':
                result = self.save_game_menu()
            elif action == '帮助':
                result = self.show_help()
            else:
                result = "无效指令！"
            
            if result:
                print("\n" + result)
            
            enter_result = self.enter_room()
            if enter_result:
                print(enter_result)
            
            if self.game_over:
                break
            
            input("\n按回车键继续...")
        
        self.print_separator()
        print("\n【游戏结束】")
        print(f"你达到了 Lv.{self.player.level}")
        print(f"探索了 {len(self.player.rooms_explored)} 个房间")
        print(f"获得了 {self.player.gold} 金币")
        print("\n感谢游玩！")
        input("\n按回车键返回主菜单...")
    
    def run(self):
        """运行游戏"""
        while True:
            choice = self.show_main_menu()
            
            if choice == '1':
                self.create_character()
                self.game_loop()
            elif choice == '2':
                if self.load_game_menu():
                    self.game_loop()
            elif choice == '3':
                saves = self.save_manager.list_saves()
                if saves:
                    print("\n【存档列表】")
                    for save in saves:
                        print(f"  - {save['player_name']} Lv.{save['player_level']} {save['player_class']} | {save['saved_at']}")
                else:
                    print("\n没有找到存档。")
                input("\n按回车键返回...")
            elif choice == '4':
                print("\n感谢游玩！再见！")
                break
            else:
                print("\n无效选择！")
                input("按回车键继续...")


def main():
    """主函数"""
    game = Game()
    game.run()


if __name__ == "__main__":
    main()
