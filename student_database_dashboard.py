# ---------------------------------------------------------------
# Student Database Management System (Streamlit + MySQL)
#
# This Streamlit application allows users to manage student
# records stored in a MySQL database. The app supports searching,
# inserting, updating, and deleting student data through a simple
# web interface. It also includes a built-in SQL Query Console
# that allows users to execute custom SQL commands directly from
# the Streamlit UI.
#
# Technologies used:
# Streamlit → UI Framework
# SQLAlchemy → Database ORM & Connection Pooling
# PyMySQL → MySQL Driver
# MySQL → Database (college.student table)

                # Streamlit
                #     ↓
                # SQLAlchemy
                #     ↓
                # Driver (pymysql)
                #     ↓
                # MySQL Server
                #     ↓
                # Database (college)
# ---------------------------------------------------------------
import pandas as pd
import streamlit as st
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

        # Streamlit App
        #       ↓
        # st.connection()
        #       ↓
        # SQLAlchemy Engine
        #       ↓
        # Connection Pool
        #       ↓
        # MySQL (PyMySQL driver)
conn = st.connection("my_database")


st.title("Student Records Manager (Streamlit + MySQL)")
st.write("""A web-based database management app that allows users to
 search, insert, update, and delete student records. The app
 uses Streamlit for UI and SQLAlchemy with PyMySQL to connect
 to a MySQL database. It also includes an SQL console for
 executing custom queries directly from the interface.""")

#========Search Student by Roll Number========#
search_roll = st.number_input("Search Student by Roll Number", step=1)

if st.button("Search"):
    search_query = """
    SELECT * FROM student
    WHERE roll_no = :id
    """

    df = conn.query(
        search_query,
        params={"id": search_roll},
        ttl=0
        )

    if df.empty:
        st.warning("⚠️ Student not found.")
    else:
        st.dataframe(df)


#========Input Fields========#
col1, col2 = st.columns(2)

with col1:
    id = st.number_input("Enter Student Roll No.")
    name = st.text_input("Enter Student Name")

with col2:
    marks = st.number_input("Enter Student Marks")
    city = st.text_input("Enter Student City")

#========Insert, Update and Delete Queries========#
Insert, Update, Delete = st.columns(3)
#======Insert Query========#
if Insert.button("Insert"):
    Insert_query = text("""
    INSERT INTO student 
    (roll_no, stu_name, marks, city)
    VALUES 
    (:id, :name, :marks, :city)
    """)
    try:
        with conn.session as session:
            # Start session
            #     ↓
            # connection borrowed from pool
            #     ↓
            # Execute SQL
            #     ↓
            # Commit
            #     ↓
            # Return connection to pool(we can Control Pool Size also)
            session.execute(
                Insert_query,
                {"id": id, "name": name, "marks": marks, "city": city}
            )
            session.commit()
        st.success("✅ Data inserted successfully!")
    
    except IntegrityError:
        st.warning("⚠️ Roll No. already exists. Please enter a unique Roll No.")
    except Exception as e:
        st.error(f"An error occurred: {e}")

#======Update Query========#
if Update.button("Update"):
    update_query = text("""
    UPDATE student
    SET stu_name = :name, marks = :marks, city = :city
    WHERE roll_no = :id
    """)

    with conn.session as session:
        data = session.execute(
            update_query, 
            {"id": id, "name": name, "marks": marks, "city": city}
        )
        session.commit()

    if data.rowcount == 1:
        st.success("Student record updated successfully!")
    else:
        st.warning("⚠️ This student record is not available.")

#======Delete Query========#
if Delete.button("Delete"):
    delete_query = text("""
    DELETE FROM student
    WHERE roll_no = :id
    """)

    with conn.session as session:
        data = session.execute(
            delete_query, 
            {"id": id}
        )
        session.commit()

    if data.rowcount == 1:
        st.success("Student deleted successfully!")
    else:
        st.warning("⚠️ This student record is not available.")

#===========Select database and table which Records you want to see===========#
st.subheader("Select database and table which Records you want see")

database, table = st.columns(2)

# -------- GET DATABASES -------- #
db_query = "SHOW DATABASES"
db_df = conn.query(db_query, ttl=0)

databases = db_df.iloc[:,0].tolist()

# find index of default database
default_db_index = databases.index("railway") if "railway" in databases else 0

database_content = database.selectbox(
    "Select Database",
    databases,
    index=default_db_index
)
# -------- GET TABLES FROM SELECTED DATABASE -------- #

table_query = f"""
SELECT table_name 
FROM information_schema.tables
WHERE table_schema = '{database_content}'
"""

table_df = conn.query(table_query, ttl=0)

tables = table_df.iloc[:,0].tolist()

# find index of default table
default_table_index = tables.index("student") if "student" in tables else 0

table_content = table.selectbox(
    "Select Table",
    tables,
    index=default_table_index
)

# -------- SHOW TABLE DATA -------- #

if table_content:

    
    query = f"SELECT * FROM {database_content}.{table_content}"

    df = conn.query(query, ttl=0)

    st.dataframe(df)

# -------- Student Statistics -------- #

if table_content == "student" and "marks" in df.columns:

    st.subheader("Database Statistics")

    col1, col2 = st.columns(2)

    total_students = len(df)
    avg_marks = df["marks"].mean()

    col1.metric("Total Students", total_students)
    col2.metric("Average Marks", round(avg_marks, 2))

#========SQL Query Console========#
# Final Flow of the SQL Console
# User writes SQL
#         ↓
# Click Execute
#         ↓
# Split queries
#         ↓
# Loop through queries
#         ↓
# SELECT → show table
# INSERT/UPDATE/DELETE → run session
#         ↓
# Show success or error
st.subheader("SQL Query Console")

sql_input = st.text_area(
    "Write MySQL Queries (multiple queries allowed)",
    height=150,
    placeholder="Example:\nSELECT * FROM student;\nDELETE FROM student WHERE roll_no=101;"
)

if st.button("Execute SQL"):

    # Split Multiple Queries
    queries = sql_input.split(";")

    try:
        # Loop Through Each Query
        for q in queries:
            
            # Remove Extra Spaces
            q = q.strip()

            # Skip Empty Queries
            if q == "":
                continue
            
            result = conn.session.execute(text(q))
            if result.returns_rows:

                rows = result.fetchall()
                columns = result.keys()

                df = pd.DataFrame(rows, columns=columns)

                st.dataframe(df)

            else:
                conn.session.commit()
                st.success(f"Executed: {q}")

    except Exception as e:
        st.error(f"Error: {e}")

#========Sidebar Database Info===========#

#========Show All database=========#
st.sidebar.title("Database Info")

database = conn.session.execute(text("SHOW DATABASES"))
if database.returns_rows:

    rows = database.fetchall()
    columns = database.keys()

    df = pd.DataFrame(rows, columns=columns)

# Show database name
st.sidebar.write(df)

#===========This Database and Table used=========# 
st.sidebar.subheader("This Database and Table used")

query = (f"""
     SELECT table_schema AS Database_name,
            table_name AS Table_name
     FROM information_schema.tables
     WHERE table_schema = '{database_content}';
     """)
try:
    with conn.session as session:

        result = session.execute(text(query))

        if result.returns_rows:

            rows = result.fetchall()
            columns = result.keys()

            df = pd.DataFrame(rows, columns=columns)

            # Show database name
            st.sidebar.write(df)

except Exception as e:
    st.sidebar.error(e)
