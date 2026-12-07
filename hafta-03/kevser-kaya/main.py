import json

def save_members():
    with open("members.json", "w", encoding="utf-8") as file:
        json.dump(members, file, ensure_ascii=False)

def load_members():
    global members

    try:
        with open("members.json", "r", encoding="utf-8") as file:
            members = json.load(file)

    except FileNotFoundError:
        members = []

class MemberNotFoundError(Exception):
    pass

members =[]

def add_member():
    new_member=input("Enter the member name: ").strip()
    members.append(new_member.lower())
    save_members()
    print(f"{new_member} successfully added.")

def list_member():
    for m in members:
        print(m)
def search_member():
    search_name=input("Search member:")
    search_name=search_name.strip().lower()
    Found=False
    for member in members:
        if member==search_name:
            print("Member found!")
            Found=True
            break
        
    if not Found:
        print("Member not found !")
        
def delete_member():
    delete_name=input("Enter member name to delete: ").strip().lower()


    for search in members:
        if search==delete_name:
            members.remove(search)
            print("Member deleted successfully.")
            save_members()
            return
    raise MemberNotFoundError("Member not found.")

load_members()

while True:
    print("\tMENU\t")
    print("1-Add")
    print("2-List Members")
    print("3-Search Member")
    print("4-Delete Member")
    print("5-Exit ")

    choice=input("Select an option:")

    if choice=="1":
        add_member()
    elif choice=="2":
        list_member()
    elif choice=="3":
        search_member()
    elif choice=="4":
        try:
            delete_member()
        except MemberNotFoundError as error:
            print(error)
    elif choice=="5":
        print("Exiting program...")
        break
    else:
        print("Invalid choice. Please try again.")
    