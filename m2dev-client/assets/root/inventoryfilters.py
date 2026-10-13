"""Read-only inventory categories. Filtering never changes physical item cells."""
import item

CATEGORIES = (("all", "Tümü"), ("equipment", "Ekipman"),
              ("material", "Malzeme"), ("consumable", "Tüketim"), ("other", "Diğer"))

def Category(vnum):
    if not vnum:
        return None
    item.SelectItem(vnum)
    kind = item.GetItemType()
    if kind in (item.ITEM_TYPE_WEAPON, item.ITEM_TYPE_ARMOR, item.ITEM_TYPE_COSTUME):
        return "equipment"
    if kind == item.ITEM_TYPE_MATERIAL:
        return "material"
    if kind in (item.ITEM_TYPE_USE, item.ITEM_TYPE_AUTOUSE):
        return "consumable"
    return "other"

def Matches(category, vnum):
    return category == "all" or Category(vnum) == category
