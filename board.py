"""A tiny local task board using only the standard library."""

import argparse
import json
from pathlib import Path

STATES = ("todo", "doing", "done")


def load_board(path):
    path = Path(path)
    if not path.exists():
        return []
    cards = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(cards, list):
        raise ValueError("Board must be a JSON list")
    ids = set()
    for card in cards:
        if not isinstance(card, dict):
            raise ValueError("Each card must be an object")
        card_id = card.get("id")
        title = card.get("title")
        if (type(card_id) is not int or card_id < 1 or card_id in ids
                or not isinstance(title, str) or not title.strip()
                or card.get("status") not in STATES):
            raise ValueError("Invalid or duplicate card")
        ids.add(card_id)
    return cards


def save_board(path, cards):
    Path(path).write_text(json.dumps(cards, indent=2) + "\n", encoding="utf-8")


def add_card(cards, title):
    title = title.strip()
    if not title:
        raise ValueError("Title cannot be empty")
    card = {"id": max((c["id"] for c in cards), default=0) + 1,
            "title": title, "status": "todo"}
    cards.append(card)
    return card


def move_card(cards, card_id, status):
    if status not in STATES:
        raise ValueError("Unknown status")
    for card in cards:
        if card["id"] == card_id:
            card["status"] = status
            return card
    raise ValueError(f"Card {card_id} not found")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file", type=Path, default=Path("board.json"))
    commands = parser.add_subparsers(dest="command", required=True)
    add = commands.add_parser("add", help="Add a todo card")
    add.add_argument("title")
    commands.add_parser("list", help="List cards")
    move = commands.add_parser("move", help="Change a card's status")
    move.add_argument("id", type=int)
    move.add_argument("status", choices=STATES)
    args = parser.parse_args(argv)
    try:
        cards = load_board(args.file)
        if args.command == "add":
            add_card(cards, args.title)
        elif args.command == "move":
            move_card(cards, args.id, args.status)
        if args.command == "list":
            for card in cards:
                print(f"{card['id']} [{card['status']}] {card['title']}")
        else:
            save_board(args.file, cards)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
