from connect_database import conn
import requests
from errors import DataNotFound
from psycopg2.extras import execute_values
 

def seedUsers() -> None:
    numbers = input('Enter the number of users you want to add: ')

    try:
        response = requests.get(f"https://randomuser.me/api/?results={numbers}")
        if response:
            data = response.json()
            members = []

            for member in data['results']:

                fullName = f"{member['name']['first']} {member['name']['last']}"

                members.append((fullName, member['email'], member['cell'], member['location']['city']))

            # print(members)

            with conn.cursor() as cur:
    
                execute_values(
                    cur,
                    """
                    INSERT INTO members
                    (member_name, email, phone, address)
                    VALUES %s
                    ON CONFLICT DO NOTHING;
                    """,
                    members
                )

            conn.commit()
            print('Members added successfully...')
    
        else:
            raise DataNotFound('No response found')
    except DataNotFound as e:
        print(e)


if __name__ == '__main__':
    seedUsers()