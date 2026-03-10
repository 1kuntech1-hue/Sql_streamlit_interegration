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

#===========Show All Student Records===========#
st.subheader("All Student Records")

query = "SELECT * FROM student"

df = conn.query(query, ttl=0)

st.dataframe(df)

#==========Datatbase Stataricstics=============#
st.subheader("Database Statistics")

total_query = "SELECT COUNT(*) AS total_students FROM student"
avg_query = "SELECT AVG(marks) AS avg_marks FROM student"

total_df = conn.query(total_query, ttl=0)
avg_df = conn.query(avg_query, ttl=0)

col1, col2 = st.columns(2)

col1.metric("Total Students", int(total_df["total_students"][0]))
col2.metric("Average Marks", round(avg_df["avg_marks"][0],2))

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
            
            # Check if Query is SELECT
            if q.lower().startswith("select"): # converts text to lowercase
                
                # Run SELECTED Query and Display Results
                df = conn.query(q, ttl=0)
                st.dataframe(df)

            else:
                with conn.session as session:
                    session.execute(text(q))
                    session.commit()

                st.success(f"Executed: {q}")

    except Exception as e:
        st.error(f"Error: {e}")
