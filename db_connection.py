import mysql.connector

def get_connection():
    connection = mysql.connector.connect(
        user="root",
        password="2835",
        database="shoe_store",
        host="localhost"
    )

    return connection