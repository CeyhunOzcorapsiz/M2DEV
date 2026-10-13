"""Run production page mapping, category filtering and layouts without a native game session."""
import ast
import importlib.util
from pathlib import Path
import sys
import types
root=Path(__file__).resolve().parents[3]
assets=root/'m2dev-client/assets'
class Constants(types.ModuleType):
    def __getattr__(self,name):
        if name.startswith('__'):raise AttributeError(name)
        return 113 if name=='EQUIPMENT_BELT' else name
item=Constants('item')
for index,key in enumerate(('WEAPON','ARMOR','COSTUME','MATERIAL','USE','AUTOUSE')):
    setattr(item,'ITEM_TYPE_'+key,index)
selected=[0]
item.SelectItem=lambda vnum:selected.__setitem__(0,vnum)
item.GetItemType=lambda:selected[0]%7
sys.modules['item']=item
sys.modules['uiScriptLocale']=Constants('uiScriptLocale')
sys.modules['uimodern']=types.SimpleNamespace(ModernizeInventoryLayout=lambda layout:None)
spec=importlib.util.spec_from_file_location('inventoryfilters',assets/'root/inventoryfilters.py')
filters=importlib.util.module_from_spec(spec);spec.loader.exec_module(filters)
sys.modules['inventoryfilters']=filters
def flatten(node):
    yield node
    for child in node.get('children',()):yield from flatten(child)
class Button:
    def __init__(self):self.down=False
    def Down(self):self.down=True
    def SetUp(self):self.down=False
class Slots:
    def __init__(self):self.visible={};self.disabled=set()
    def ClearSlot(self,i):self.visible.pop(i,None)
    def SetItemSlot(self,i,vnum,count):self.visible[i]=(vnum,count)
    def DisableSlot(self,i):self.disabled.add(i)
    def EnableSlot(self,i):self.disabled.discard(i)
    def DeactivateSlot(self,i):pass
    def RefreshSlot(self):pass
source=(assets/'root/uiinventory.py').read_text(encoding='utf-8')
tree=ast.parse(source)
original=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='InventoryWindow')
names={'SetInventoryPage','SetInventoryCategory','__CategoryAllowsSlot','RefreshBagSlotWindow',
       '__InventoryLocalSlotPosToGlobalSlotPos','SelectEmptySlot','SelectItemSlot','UseItemSlot','OverInItem'}
methods=[node for node in original.body if isinstance(node,ast.FunctionDef) and node.name in names]
mini=ast.Module(body=[ast.ClassDef(name='InventoryWindow',bases=[],keywords=[],body=methods,decorator_list=[])],type_ignores=[])
for pages in (2,4):
    bag={pages*45-1:4,0:7,45:3}
    player=types.SimpleNamespace(INVENTORY_PAGE_COUNT=pages,INVENTORY_PAGE_SIZE=45,
        EQUIPMENT_SLOT_START=pages*45,IsCostumeSlot=lambda cell:False,IsEquipmentSlot=lambda cell:cell>=pages*45,
        GetItemIndex=lambda cell:bag.get(cell,0),GetItemCount=lambda cell:1 if cell in bag else 0)
    sys.modules['player']=player
    app=types.SimpleNamespace(ENABLE_INVENTORY_OVERHAUL=pages==4,ENABLE_NEW_EQUIPMENT_SYSTEM=False)
    state={'player':player,'app':app,'item':item,'constInfo':types.SimpleNamespace(IS_AUTO_POTION=lambda vnum:False)}
    exec(compile(ast.fix_missing_locations(mini),'production_inventory_methods','exec'),state)
    inv=state['InventoryWindow']();inv.inventoryTab=[Button() for _ in range(pages)]
    inv.wndItem=Slots();inv.wndBelt=None;inv.inventoryCategory='all';inv.categoryButtons=[]
    for page in range(pages):
        inv.SetInventoryPage(page)
        assert [button.down for button in inv.inventoryTab]==[i==page for i in range(pages)]
        assert inv._InventoryWindow__InventoryLocalSlotPosToGlobalSlotPos(44)==page*45+44
        assert inv._InventoryWindow__InventoryLocalSlotPosToGlobalSlotPos(pages*45)==pages*45
    inv.SetInventoryPage(-1);assert inv.inventoryPageIndex==pages-1
    inv.SetInventoryPage(pages);assert inv.inventoryPageIndex==pages-1
    if pages==4:
        inv.SetInventoryCategory('consumable');assert inv.inventoryPageIndex==3
        assert inv.wndItem.visible=={44:(4,0)}
        inv.SetInventoryPage(0);assert not inv.wndItem.visible
        assert 0 in inv.wndItem.disabled
        # A hidden occupied cell must not be treated as an empty drop destination.
        inv.SelectEmptySlot(0);inv.SelectItemSlot(0);inv.UseItemSlot(0);inv.OverInItem(0)
        inv.SetInventoryCategory('all');assert 0 in inv.wndItem.visible and not inv.wndItem.disabled
    item.EQUIPMENT_BELT=pages*45+23
    namespace={'SCREEN_WIDTH':1280,'SCREEN_HEIGHT':720}
    path=assets/'uiscript/uiscript/inventorywindow.py'
    exec(compile(path.read_text(encoding='utf-8'),str(path),'exec'),namespace)
    nodes=list(flatten(namespace['window']))
    tabs=[n for n in nodes if n['name'].startswith('Inventory_Tab_') and n.get('type')=='radio_button']
    assert len(tabs)==pages
    if pages==4:assert [n['x'] for n in tabs]==[10,50,90,130]
    equipment=next(n for n in nodes if n['name']=='EquipmentSlot')
    assert min(slot['index'] for slot in equipment['slot'])==pages*45
print('Production inventory UI page/filter/layout regressions passed (2/4 pages)')
