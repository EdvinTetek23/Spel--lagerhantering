import curses
import csv
import uuid

def truncate(word, le=20):
    if len(word) > le:
        return word[:le] + " - "
    else:
        return word
    
def view_inventory(games, max_width):
    separator = "-" * (max_width - 1)

    # Header
    header = f"{'#':<4} {'ID':<36} {'NAME':<20} {'DESCRIPTION':<20} {'GENRE':<10} {'PLATFORM':<10} {'YEAR':<6} {'DEVELOPER':<15}"
    header = header[:max_width - 1]

    rows = []
    for index, game in enumerate(games, 1):
        game_id = game['ID']
        name = truncate(game['Game Name'], 20)
        desc = truncate(game['Description'], 20)
        genre = truncate(game['Genre'], 10)
        platform = truncate(game['Platform'], 10)
        year = game['Release Year']
        developer = truncate(game['Developer'], 15)

        row = f"{index:<4} {game_id:<36} {name:<20} {desc:<20} {genre:<10} {platform:<10} {year:<6} {developer:<15}"
        row = row[:max_width - 1]

        rows.append(row)

    return "\n".join([header, separator] + rows)

CSV_FILE = "games.csv"
FIELDNAMES = ["ID", "Game Name", "Description", "Genre", "Platform", "Release Year", "Developer"]

def load_games():
    games = []
    try:
        with open(CSV_FILE, mode='r', newline='', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                games.append(row)
    except FileNotFoundError:
        with open(CSV_FILE, mode='w', newline='', encoding='utf-8') as file:
            writer = csv.DictWriter(file, fieldnames=FIELDNAMES)
            writer.writeheader()
    return games

def save_games(games):
    with open(CSV_FILE, mode='w', newline='', encoding='utf-8') as file:
        writer = csv.DictWriter(file, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(games)

MENU_OPTIONS = [
    "Visa alla spel",
    "Visa spel via ID",
    "Lägg till spel",
    "Ta bort spel",
    "Redigera spel",
    "Avsluta"
]

def draw_menu(screen, selected_index):
    screen.clear()
    screen.addstr(0, 0, "Lagerhanterare - Använd ↑ ↓ och ENTER\n", curses.A_BOLD)

    for idx, option in enumerate(MENU_OPTIONS):
        if idx == selected_index:
            screen.addstr(idx + 2, 2, f"> {option}", curses.A_REVERSE)
        else:
            screen.addstr(idx + 2, 2, f"  {option}")

    screen.refresh()

def menu_loop(screen):
    curses.curs_set(0)
    selected = 0
    games = load_games()

    while True:
        draw_menu(screen, selected)
        key = screen.getch()

        if key == curses.KEY_UP:
            selected = (selected - 1) % len(MENU_OPTIONS)
        elif key == curses.KEY_DOWN:
            selected = (selected + 1) % len(MENU_OPTIONS)
        elif key == curses.KEY_ENTER or key in [10, 13]:
            if selected == 0:
                show_all_games(screen, games)
            elif selected == 1:
                show_game_by_id(screen, games)
            elif selected == 2:
                add_game(screen, games)
            elif selected == 3:
                remove_game(screen, games)
            elif selected == 4:
                edit_game(screen, games)
            elif selected == 5:
                break

def wait_for_key(screen):
    screen.addstr("\nTryck på valfri tangent för att fortsätta...")
    screen.getch()

def show_all_games(screen, games):
    screen.clear()
    height, width = screen.getmaxyx()

    if not games:
        screen.addstr("Inga spel hittades!\n")
    else:
        table = view_inventory(games, width)
        screen.addstr(table)

    wait_for_key(screen)


def get_input(screen, prompt):
    curses.echo()
    screen.clear()
    screen.addstr(prompt)
    value = screen.getstr().decode()
    curses.noecho()
    return value

def show_game_by_id(screen, games):
    game_id = get_input(screen, "Ange spel-ID: ")
    screen.clear()

    for game in games:
        if game["ID"] == game_id:
            for k, v in game.items():
                screen.addstr(f"{k}: {v}\n")
            wait_for_key(screen)
            return

    screen.addstr("Spel hittades inte.\n")
    wait_for_key(screen)

def add_game(screen, games):
    new_game = {
        "ID": str(uuid.uuid4()),
        "Game Name": get_input(screen, "Namn: "),
        "Description": get_input(screen, "Beskrivning: "),
        "Genre": get_input(screen, "Genre: "),
        "Platform": get_input(screen, "Plattform: "),
        "Release Year": get_input(screen, "Releaseår: "),
        "Developer": get_input(screen, "Utvecklare: "),
    }

    games.append(new_game)
    save_games(games)

    screen.addstr("\nSpelet har lagts till!\n")
    wait_for_key(screen)

def remove_game(screen, games):
    game_id = get_input(screen, "ID att ta bort: ")
    screen.clear()

    for i, game in enumerate(games):
        if game["ID"] == game_id:
            games.pop(i)
            save_games(games)
            screen.addstr("Spelet borttaget!\n")
            wait_for_key(screen)
            return

    screen.addstr("Spel hittades inte.\n")
    wait_for_key(screen)

def edit_game(screen, games):
    game_id = get_input(screen, "ID att redigera: ")
    screen.clear()

    for game in games:
        if game["ID"] == game_id:
            for key in FIELDNAMES[1:]:
                new_value = get_input(screen, f"{key} ({game[key]}): ")
                if new_value.strip():
                    game[key] = new_value

            save_games(games)
            screen.addstr("Uppdaterat!\n")
            wait_for_key(screen)
            return

    screen.addstr("Spel hittades inte.\n")
    wait_for_key(screen)

def main():
    curses.wrapper(menu_loop)

if __name__ == "__main__":
    main()

