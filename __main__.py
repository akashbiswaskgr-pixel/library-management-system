from connect_database import conn
from errors import InvalidName, DataNotFound

operations = {
    1: 'Find books by author name',
    2: 'Find members who has overdue books',
    3: 'Check top 3 most-borrowed books',
    4: 'Find members who never borrowed'
}

try: 
    while True:
        print()
        for key,value in operations.items():
            print(f'{key} : {value}')

        try:
            choice = int(input('Enter your choice: '))
        except ValueError:
            print('Please enter a number from 1 to 4.')
            continue

        match choice:
            
            case 1:
                author = input('Enter the name of the author: ').strip()

                if not author:
                    print('Enter an author name please.')
                    continue

                try:
                    with conn.cursor() as cur:
                        cur.execute(
                            """
                            SELECT
                            a.author_name AS author,
                            b.title AS book_name
                            FROM authors a
                            LEFT JOIN books b
                            ON a.author_id = b.author_id
                            WHERE a.author_name ILIKE %s;
                            """,
                            (f"%{author}%",)
                        )

                        data = cur.fetchall()

                        if data:
                            for row in data:
                                print(f"Book Name: {row[1]} - Author: {row[0]}")
                        else:
                            raise InvalidName('The author is not found')

                except InvalidName as e:
                    print(e)
                    conn.rollback()

                else:
                    conn.commit()
                    

            case 2:
                try:
                    print('Members who has overdue books: ')
                    with conn.cursor() as cur:
                        cur.execute(
                            """
                            select m.member_id, m.member_name, bi.due_date from borrowings bi
                            left join members m on m.member_id = bi.member_id
                            where due_date < current_date and returned_at is null
                            order by m.member_id;

                            """
                        )

                        data = cur.fetchall()
                        
                        if data:
                            for row in data:
                                print(f"Member ID: {row[0]} || Member Name: {row[1]} || Due Date: {row[2]}")
                        else:
                            raise DataNotFound('No data found')
                except DataNotFound as e:
                    print(e)
                    conn.rollback()
                else:
                    conn.commit()

            case 3:
                try:
                    print('Top 3 most-borrowed books: ')
                    with conn.cursor() as cur:
                        cur.execute(
                            """
                            select b.title, count(bi.book_id) as Top_count from borrowings bi
                            left join books b on bi.book_id = b.book_id 
                            group by b.title order by count(bi.book_id) desc limit 3;
                    
                            """
                        )
                    
                        data = cur.fetchall()
                    
                        if data:
                            for row in data:
                                print(f"Book Title: {row[0]} || Total Count: {row[1]} ")
                        else:
                            raise DataNotFound('No data found')
                except DataNotFound as e:
                    print(e)
                    conn.rollback()
                else:
                    conn.commit()


            case 4:
                try:
                    print('Members who never borrowed: ')
                    with conn.cursor() as cur:
                        cur.execute(
                            """
                            select m.member_id, m.member_name from members m 
                            left join borrowings bi on bi.member_id = m.member_id
                            where borrowing_id is null;
                    
                            """
                        )
                
                        data = cur.fetchall()
                
                        if data:
                            for row in data:
                                print(f"Member ID: {row[0]} || Member Name: {row[1]} ")
                        else:
                            raise DataNotFound('No members found')
                except DataNotFound as e:
                    print(e)
                    conn.rollback()
                else:
                    conn.commit()

            case _:
                print('Invalid choice. Please enter a number from 1 to 4.')
            
finally:             
    conn.close()


    
    
   