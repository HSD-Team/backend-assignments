import json


class MemberNotFoundError(Exception):
    pass
    

def tr_lower(text: str) -> str:
    return text.replace("I", "ı").replace("İ", "i").lower()

def load_members():
    try:
        with open("members.json", "r", encoding="UTF-8") as file:
            return json.load(file)
        
    except FileNotFoundError:
        return []


def save_members(members):
    with open("members.json", "w", encoding="utf-8") as file:
        json.dump(members, file, ensure_ascii=False, indent=2)


def add_member(name: str):
    members = load_members()
    members.append({"name": name})
    save_members(members)


def find_members(query):
    members = load_members()
    results = []
    for member in members:
        if tr_lower(query) in tr_lower(member["name"]):
            results.append(member)
    return results


def delete_member(name):
    members = load_members()
    kept = [m for m in members if tr_lower(m["name"]) != tr_lower(name)]

    if len(kept) == len(members):
        raise MemberNotFoundError("Member not found")

    save_members(kept)
    


    






























