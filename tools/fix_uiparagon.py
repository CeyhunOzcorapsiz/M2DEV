path = r"c:\Users\Ceyhun\Desktop\M2DEV\m2dev-client\assets\root\uiparagon.py"
with open(path, "r", encoding="latin-1") as f:
    lines = f.readlines()

new_lines = []
for line in lines:
    if "NEW TITLE LIST WINDOW" in line:
        new_lines.append('\t\tprint("NEW TITLE LIST WINDOW   ----------------------------------------------------------------------------")\n')
    elif "DELETE TITLE LIST WINDOW" in line:
        new_lines.append('\t\tprint("---------------------------------------------------------------------------- DELETE TITLE LIST WINDOW")\n')
    else:
        new_lines.append(line)

with open(path, "w", encoding="latin-1") as f:
    f.writelines(new_lines)

print("Fixed uiparagon.py successfully!")
