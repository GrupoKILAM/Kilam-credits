import os
import math
import argparse
import shutil


def create_binary_tree(base_path, depth, text_message, limit=None, spacing=140, formating='{"text":"%text%","color":"#ffffff"}'):
    """
    Creates a binary tree structure with directories and files.

    Parameters:
        base_path (str): The root directory where the tree will be created.
        depth (int): The depth of the binary tree.
        text_message (str): The message to be written in the leaf node files.
        limit (int): The message to be written in the leaf node files.
        spacing (int): Space between fragments
        formating: The json format of the text displayed (%text% for getting the text)
    """
    def create_node(path, level, pre_mid, extra_add=0):
        if pre_mid // 2 == 0:
            d = 0 if path == base_path else int(''.join(path.split('/')[1:]), 2)
            print(d)
            text_display = text_message[d:d+spacing].replace('\n', '\\n')
            formated_text = formating.replace('%text%', text_display)
            extra_addition = "\n"
            if ' ' in text_display and text_display.strip():
                left_spaces = len(text_display) - len(text_display.lstrip())
                right_spaces = len(text_display) - len(text_display.rstrip())
                if left_spaces == right_spaces or right_spaces == left_spaces + 1:
                    extra_addition += "scoreboard players add play credits 1\n"
            if limit is not None and limit < d:
                extra_addition += "scoreboard players set play credits 0\n"
                extra_addition += "scoreboard players set frames credits 0\n"
            #if limit is not None and limit <= d + 1:
            #    return
            with open(os.path.join(path, "l.mcfunction"), "w") as file:
                file.write(
                    #f"execute if score frames credits matches {d+1} run "
                    f"title @a actionbar {formated_text}" + extra_addition
                )
        else:
            # Create left and right child directories
            left_path = os.path.join(path, "0")
            right_path = os.path.join(path, "1")
            os.makedirs(left_path, exist_ok=True)
            os.makedirs(right_path, exist_ok=True)

            m = pre_mid // 2
            with open(os.path.join(path, "l.mcfunction"), "w") as file:
                file.write(
                    f"execute if score frames credits matches ..{m+ extra_add} run function credits:{left_path}/l\n" +
                    f"execute if score frames credits matches {m+1+ extra_add}.. run function credits:{right_path}/l"
                )

            print(m, extra_add, m+ extra_add)
            # Recursively create nodes for left and right subtrees
            create_node(left_path, level - 1, m, extra_add)
            create_node(right_path, level - 1, m, m + extra_add)

    # Create the root directory
    os.makedirs(base_path, exist_ok=True)
    create_node(base_path, depth, depth)


def pad_to_power_of_2(text):
    length = len(text)
    next_power = 2 ** math.ceil(math.log2(length)) if length > 0 else 1
    padded_text = text.ljust(next_power)
    return padded_text


def create_credits(credits_text: list[str], spacing=140, formating='{"text":"%text%","color":"#ffffff"}'):
    joined_text = (' '*spacing).join(credits_text)
    final_text = pad_to_power_of_2(joined_text)
    create_binary_tree("search", len(final_text), final_text, len(joined_text), spacing=spacing, formating=formating)


def create_datapack(credits_text, spacing, formatting, zip_pack, name, only_search):
    if '/' in name or '\\' in name or '~' in name:
        print("Invalid name, please use something simple like 'credits'")
        return
    create_credits(credits_text, spacing, formatting)
    if only_search:
        print("Skipping datapack creation, 'search' directory should have been created")
        return
    os.makedirs(name, exist_ok=True)
    os.makedirs(name+"/data/credits/function", exist_ok=True)
    shutil.move("search", name+"/data/credits/function")
    with open(name+"/pack.mcmeta", "w") as f:
        f.write("""{
    "pack": {
        "pack_format": 98,
            "description": [
            {
                "text": "Credits",
                "color": "gold",
                "bold": true
            },
            {
                "text": "  - ",
                "color": "white",
                "bold": false
            },
            {
                "text": "KILAM",
                "color": "#007474",
                "bold": true
            }
        ]
    }
}""")
    with open(name+"/data/credits/function/loop.mcfunction", "w") as f:
        f.write("""execute if score play credits matches 1 run scoreboard players add frames credits 1
function credits:search/l
execute if score play credits matches 1 run schedule function credits:loop 1t
execute if score play credits matches 2 run schedule function credits:loop 20t
execute if score play credits matches 2 run scoreboard players set play credits 1""")
    with open(name+"/data/credits/function/start.mcfunction", "w") as f:
        f.write("""scoreboard objectives add credits dummy
scoreboard players set frames credits 1
scoreboard players set play credits 1
schedule function credits:loop 1t""")

    if zip_pack:
        shutil.make_archive(name, 'zip', name)



def parse_args():
    parser = argparse.ArgumentParser(
        description="Create a Minecraft datapack for scrolling credits on the action bar."
    )

    parser.add_argument(
        "--credits_text",
        nargs='+',  # Accept multiple text lines
        required=True,
        help="Ordered list of text lines to display in the credits."
    )

    parser.add_argument(
        "--spacing",
        type=int,
        default=140,
        help="Space (in pixels) between consecutive text entries. Default: 140"
    )

    parser.add_argument(
        "--formatting",
        type=str,
        default='{"text":"%text%","color":"#ffffff"}',
        help='Minecraft JSON format string for each text entry. Use %text% as placeholder. Default: \'{"text":"%text%","color":"#ffffff"}\''
    )

    parser.add_argument(
        "--zip",
        action="store_true",
        default=True,
        help="Zip the datapack folder after creation."
    )
    parser.add_argument(
        "--only_search",
        action="store_true",
        help="Skips the creation of the datapack, just makes the search binary tree."
    )

    parser.add_argument(
        "--name",
        type=str,
        default="credits",
        help="Name of the datapack folder. Default: credits"
    )

    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    create_datapack(
        credits_text=args.credits_text,
        spacing=args.spacing,
        formatting=args.formatting,
        zip_pack=args.zip,
        name=args.name,
        only_search=args.only_search
    )
