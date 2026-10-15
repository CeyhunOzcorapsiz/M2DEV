"""Production wiring regressions; not a substitute for an in-game GM test."""
from pathlib import Path
import re
import sys
import types
ROOT=Path(__file__).resolve().parents[3]
def read(path):return (ROOT/path).read_text(encoding='utf-8-sig')
settings=read('m2dev-server/share/locale/english/map/metin2_map_duel/Setting.txt')
base=tuple(map(int,re.search(r'BasePosition\s+(\d+)\s+(\d+)',settings).groups()))
common=read('m2dev-server-src/src/common/dev_test_lab.h')
assert int(re.search(r'LabBaseX\s*=\s*(\d+)',common)[1])==base[0]
assert int(re.search(r'LabBaseY\s*=\s*(\d+)',common)[1])==base[1]
battle=read('m2dev-server-src/src/game/char_battle.cpp')
reward=battle.split('void CHARACTER::Reward(bool bItemDrop)',1)[1].split('void ',1)[0]
assert reward.index('DevTestLab::IsLabMap')<reward.index('DistributeExp')
for counter in ('AchievementNote','MemoryOnBossKill','ContractOnKill'):
    location=battle.index(counter)
    assert '!labKill' in battle[location-120:location],counter
item=read('m2dev-server-src/src/game/item_manager.cpp').split('void ITEM_MANAGER::SaveSingleItem',1)[1]
assert item.index('IsDevTestLabItem')<item.index('DBPacketHeader')
char=read('m2dev-server-src/src/game/char.cpp')
warp=char.split('bool CHARACTER::WarpSet',1)[1].split('void CHARACTER::WarpEnd',1)[0]
assert warp.index('BeforeWarp')<warp.index('Save();')
disconnect=char.split('void CHARACTER::Disconnect',1)[1]
assert disconnect.index('OnCharacterDisconnect')<disconnect.index('RememberReconnect')<disconnect.index('SaveReal')
assert 'CDevTestLabManager devTestLab;' in read('m2dev-server-src/src/game/main.cpp')
assert 'm_gameHandlers[DevTestLab::GCHeader]' in read('m2dev-client-src/src/UserInterface/PythonNetworkStream.cpp')
assert '{"SendDevTestLab",netSendDevTestLab,METH_VARARGS}' in read('m2dev-client-src/src/UserInterface/PythonNetworkStreamModule.cpp')
assert 'BINARY_DevTestLabInfo' in read('m2dev-client-src/src/UserInterface/PythonNetworkStreamPhaseGame.cpp')
messages=[]
for name in ('ui','uimodern','wndMgr','net','chat'):sys.modules[name]=types.ModuleType(name)
sys.modules['uimodern'].SystemBoardClass=lambda:object
sys.modules['chat'].CHAT_TYPE_INFO=1
sys.modules['chat'].AppendChat=lambda *args:messages.append(args)
namespace={}
exec(compile(read('m2dev-client/assets/root/uidevtestlab.py'),'uidevtestlab.py','exec'),namespace)
window=object.__new__(namespace['DevTestLabWindow']);window.sequence=0
window._send(1);assert len(messages)==1
packets=[]
sys.modules['net'].SendDevTestLab=lambda *args:packets.append(args) or True
window._send(3,2,0);assert packets==[(2,3,2,0)]
sys.modules['net'].SendDevTestLab=lambda *args:False
window._send(2);assert len(messages)==2
print('Lab: actual map, economy/save/warp/counter wiring and Python sender guards passed; runtime GM flow unverified')
