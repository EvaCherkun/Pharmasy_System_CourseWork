import pg8000

def get_connection():
    connection = pg8000.connect(
        host="localhost",
        database="pharmacy_system",
        user="pharmacy_admin",
        password="Ph@rm2025!"
    )
    cursor = connection.cursor()
    cursor.execute("SELECT current_user;")
    print("Connected as:", cursor.fetchone()[0])
    cursor.close()

    return connection