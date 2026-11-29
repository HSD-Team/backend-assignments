import storage


def run_menu():
    while True:
        print("""
                    1- ADD A MEMBER
                    2- LIST THE MEMBERS
                    3- FIND A MEMBER
                    4- DELETE A MEMBER
                    5- QUIT
                                        """)

        inp = input("Please type a number in the list (1-5): ").strip()

        if inp == "1":
            name = input("Please write a name: ").strip()
            storage.add_member(name)
            print("Member added.")

        elif inp == "2":
            members = storage.load_members()
            if not members:
                print("No members yet.")
            else:
                for member in members:
                    print(member["name"])

        elif inp == "3":
            query = input("Search name: ").strip()
            results = storage.find_members(query)
            if not results:
                print("Member not found.")
            else:
                for member in results:
                    print(member["name"])

        elif inp == "4":
            name = input("Name to delete: ").strip()
            try:
                storage.delete_member(name)
                print("Member deleted.")
            except storage.MemberNotFoundError as e:
                print(e)

        elif inp == "5":
            print("Bye!")
            break

        else:
            print("Please enter a number from 1 to 5.")
