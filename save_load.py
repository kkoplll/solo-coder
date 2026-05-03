"""
保存与加载模块
处理游戏状态的序列化和反序列化
"""

import json
import os
from datetime import datetime

SAVE_DIR = "saves"

class SaveLoadManager:
    """游戏存档管理器"""
    
    def __init__(self):
        self.save_dir = SAVE_DIR
        self._ensure_save_dir()
    
    def _ensure_save_dir(self):
        """确保存档目录存在"""
        if not os.path.exists(self.save_dir):
            os.makedirs(self.save_dir)
    
    def _get_save_path(self, slot_name):
        """获取存档文件路径"""
        return os.path.join(self.save_dir, f"{slot_name}.json")
    
    def _get_save_info_path(self, slot_name):
        """获取存档信息文件路径"""
        return os.path.join(self.save_dir, f"{slot_name}_info.json")
    
    def save_game(self, slot_name, game_state):
        """
        保存游戏状态
        slot_name: 存档槽位名称
        game_state: 包含 player 和 game_map 的字典
        返回是否保存成功
        """
        try:
            save_path = self._get_save_path(slot_name)
            
            save_data = {
                'player': game_state['player'].to_dict(),
                'game_map': game_state['game_map'].to_dict(),
                'current_room': list(game_state['current_room']),
                'saved_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            
            with open(save_path, 'w', encoding='utf-8') as f:
                json.dump(save_data, f, ensure_ascii=False, indent=2)
            
            save_info = {
                'slot_name': slot_name,
                'player_name': game_state['player'].name,
                'player_level': game_state['player'].level,
                'player_class': game_state['player'].class_name,
                'current_room': list(game_state['current_room']),
                'saved_at': save_data['saved_at']
            }
            
            with open(self._get_save_info_path(slot_name), 'w', encoding='utf-8') as f:
                json.dump(save_info, f, ensure_ascii=False, indent=2)
            
            return True, f"游戏已保存到存档槽位 '{slot_name}'"
        
        except Exception as e:
            return False, f"保存失败: {str(e)}"
    
    def load_game(self, slot_name):
        """
        加载游戏状态
        slot_name: 存档槽位名称
        返回 (是否成功, player对象, game_map对象, current_room, 消息)
        """
        try:
            save_path = self._get_save_path(slot_name)
            
            if not os.path.exists(save_path):
                return False, None, None, None, f"存档 '{slot_name}' 不存在"
            
            with open(save_path, 'r', encoding='utf-8') as f:
                save_data = json.load(f)
            
            from player import Player
            from map import GameMap
            
            player = Player.from_dict(save_data['player'])
            game_map = GameMap.from_dict(save_data['game_map'])
            current_room = tuple(save_data['current_room'])
            
            return True, player, game_map, current_room, f"成功加载存档 '{slot_name}'"
        
        except Exception as e:
            return False, None, None, None, f"加载失败: {str(e)}"
    
    def list_saves(self):
        """
        列出所有存档
        返回存档信息列表
        """
        if not os.path.exists(self.save_dir):
            return []
        
        saves = []
        
        for filename in os.listdir(self.save_dir):
            if filename.endswith('_info.json'):
                info_path = os.path.join(self.save_dir, filename)
                try:
                    with open(info_path, 'r', encoding='utf-8') as f:
                        save_info = json.load(f)
                        saves.append(save_info)
                except:
                    continue
        
        saves.sort(key=lambda x: x.get('saved_at', ''), reverse=True)
        
        return saves
    
    def delete_save(self, slot_name):
        """
        删除存档
        返回是否删除成功
        """
        try:
            save_path = self._get_save_path(slot_name)
            info_path = self._get_save_info_path(slot_name)
            
            if os.path.exists(save_path):
                os.remove(save_path)
            if os.path.exists(info_path):
                os.remove(info_path)
            
            return True, f"存档 '{slot_name}' 已删除"
        
        except Exception as e:
            return False, f"删除失败: {str(e)}"
    
    def save_exists(self, slot_name):
        """检查存档是否存在"""
        return os.path.exists(self._get_save_path(slot_name))


def quick_save(game_state, manager=None):
    """
    快速保存到默认槽位
    """
    if manager is None:
        manager = SaveLoadManager()
    return manager.save_game("quick_save", game_state)


def quick_load(manager=None):
    """
    快速从默认槽位加载
    """
    if manager is None:
        manager = SaveLoadManager()
    return manager.load_game("quick_save")
