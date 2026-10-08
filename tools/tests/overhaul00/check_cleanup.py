"""Verify shipped quest set and actual shortcut registrations after retirement."""
import ast
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[3]
QUEST = ROOT / 'm2dev-server/share/locale/english/quest'
ASSETS = ROOT / 'm2dev-client/assets/root'

class Cleanup(unittest.TestCase):
    def test_quest_manifest(self):
        entries = [s.strip() for s in (QUEST / 'locale_list').read_text().splitlines()
                   if s.strip() and not s.lstrip().startswith('#')]
        self.assertEqual(len(entries), len(set(entries)))
        for name in entries:
            self.assertTrue((QUEST / name).is_file(), name)
            self.assertNotRegex(name, r'^(?:collect_quest_|check_collect_reward)')
        self.assertIn('collect_herb_lv10.quest', entries)
        self.assertIn('main_quest_lv30.quest', entries)

    def test_no_retired_imports(self):
        retired = {'cw_switchbot', 'cw_lootfilter', 'cw_player', 'uiparagon', 'test_affect'}
        for name in retired:
            self.assertFalse((ASSETS / (name+'.py')).exists())
        for path in ASSETS.glob('*.py'):
            text = path.read_text(encoding='utf-8-sig')
            for name in retired:
                self.assertIsNone(re.search(r'\b(?:import|from)\s+'+name+r'\b', text), str(path))

    def test_shortcuts_are_unique_and_keep_routes(self):
        tree = ast.parse((ASSETS / 'game.py').read_text(encoding='utf-8'))
        registrations = {}
        for node in ast.walk(tree):
            if not isinstance(node, ast.Assign):
                continue
            for target in node.targets:
                if not (isinstance(target, ast.Subscript) and isinstance(target.value, ast.Name)
                        and target.value.id == 'onPressKeyDict'):
                    continue
                key = ast.unparse(target.slice)
                self.assertNotIn(key, registrations, key)
                registrations[key] = ast.unparse(node.value)
        for key, callback in {'F5':'ToggleSwitchbot', 'F6':'ToggleLootFilter', 'F7':'ToggleStarMapWindow',
                              'X':'ToggleStarMapWindow', 'F8':'ToggleBiologistWindow',
                              'F9':'ToggleDungeonInfoWindow', 'F10':'ToggleBattlePassWindow',
                              'F11':'ToggleOfflineShopWindow', 'F12':'ToggleLiveLootWindow',
                              'U':'ToggleEmblemWindow', 'Y':'ToggleAlternativeArtsHUD'}.items():
            self.assertIn(callback, registrations['app.DIK_'+key])

if __name__ == '__main__':
    unittest.main()
