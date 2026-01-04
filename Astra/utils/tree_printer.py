from pystyle import Colors, Colorate

def print_tree(data, title=""):
    if title:
        print()
        print(Colorate.Horizontal(Colors.purple_to_blue, title))
    
    def print_dict_tree(obj, prefix="", is_last=True):
        if isinstance(obj, dict):
            items = list(obj.items())
            for i, (key, value) in enumerate(items):
                is_last_item = i == len(items) - 1
                current_prefix = "└─ " if is_last_item else "├─ "
                line = f"{prefix}{current_prefix}{key}:"
                print(Colorate.Horizontal(Colors.blue_to_purple, line))
                
                if isinstance(value, (dict, list)):
                    next_prefix = prefix + ("   " if is_last_item else "│  ")
                    print_dict_tree(value, next_prefix, is_last_item)
                else:
                    next_prefix = prefix + ("   " if is_last_item else "│  ")
                    if value is None:
                        line = f"{next_prefix}└─ None"
                    else:
                        line = f"{next_prefix}└─ {value}"
                    print(Colorate.Horizontal(Colors.purple_to_blue, line))
        elif isinstance(obj, list):
            for i, item in enumerate(obj):
                is_last_item = i == len(obj) - 1
                current_prefix = "└─ " if is_last_item else "├─ "
                line = f"{prefix}{current_prefix}[{i}]"
                print(Colorate.Horizontal(Colors.blue_to_purple, line))
                if isinstance(item, (dict, list)):
                    next_prefix = prefix + ("   " if is_last_item else "│  ")
                    print_dict_tree(item, next_prefix, is_last_item)
                else:
                    next_prefix = prefix + ("   " if is_last_item else "│  ")
                    line = f"{next_prefix}└─ {item}"
                    print(Colorate.Horizontal(Colors.purple_to_blue, line))
        else:
            line = f"{prefix}└─ {obj}"
            print(Colorate.Horizontal(Colors.purple_to_blue, line))
    
    print_dict_tree(data)
    print()

