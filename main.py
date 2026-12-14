import streamlit as st

from app_model.db import connect_database
from app_model.schema import create_user_table
from app_model.session import init_session, log_in, log_out
from app_model.users import get_user, login_user, register_user,get_security_question,verify_security_answer,reset_password
from app_model.validation import is_valid_password
from app_model.two_factor import (
    generate_secret,
    generate_qr_code,
    verify_code
)



st.set_page_config(page_title="CST1510 Data App", layout="wide")
init_session()


   
if "pending_2fa_username" not in st.session_state:
    st.session_state["pending_2fa_username"] = None

if "registration_name" not in st.session_state:
    st.session_state["registration_name"] = None

if "registration_password" not in st.session_state:
    st.session_state["registration_password"] = None

if "registration_secret" not in st.session_state:
    st.session_state["registration_secret"] = None


if "registration_security_question" not in st.session_state:
    st.session_state["registration_security_question"] = None

if "registration_security_answer" not in st.session_state:
    st.session_state["registration_security_answer"] = None


if "recovery_username" not in st.session_state:
    st.session_state.recovery_username= None

if "recovery_question" not in st.session_state:
    st.session_state.recovery_question = None


if "recovery_verified" not in st.session_state:
    st.session_state.recovery_verified= False

conn = connect_database()
create_user_table(conn)

st.title("CST1510 InsightHub")

if st.session_state["logged_in"]:
    st.success(f"You are logged in as {st.session_state['username']}.")
    st.write("Use the menu on the left: **Data**, **Dashboard** and **Manage**.")
    if st.button("Log out"):
        log_out()
        st.rerun()


elif st.session_state["pending_2fa_username"] is not None:
    st.subheader("Two-Factor authentication")

    st.info(
        "Your username and password are correct."
        "Please enter you 2FA code to continue"
    )

    pending_username=st.session_state["pending_2fa_username"]

    user=get_user(conn, pending_username)
    

    if user is None:
        st.error("User not found")
        st.session_state["pending_2fa_username"] = None
        st.rerun()

    else:
        with st.form("two_factor_form"):


            code=st.text_input("Enter your 2FA code",max_chars=6)


            verify_submitted=st.form_submit_button("Verify")


        if verify_submitted:

            if user[5]==1 and user[4] is not None: #check that 2FA is enabled and a secret exists


                if verify_code(user[4], code.strip()):
                    log_in(user[1],user[3]) #now user is logged in
                
                #clearing pending authentication
                    st.session_state["pending_2fa_username"] = None

                    st.success("Two-factor authentication successful!")

                    st.rerun()

                else:
                    st.error("Invalid 2FA code.Please try again")

            else:
                st.error("Two-factor authentication is not properly configured.Login cannot continue.")
        
        if st.button("Cancel login"):

            st.session_state["pending_2fa_username"] = None

            st.rerun()




else:
    login_tab, register_tab, forgot_tab= st.tabs(["Log in", "Register", "Forgot Password"])

    with login_tab:

        
            with st.form("login_form"):
                username = st.text_input("Username")
                password = st.text_input("Password", type="password")
                submitted = st.form_submit_button("Log in")
            if submitted:
                ok, message = login_user(conn, username, password)
                if ok:
                    st.session_state["pending_2fa_username"] =username.strip()
                    

                    st.rerun()
                    
                    
                    
                else:
                    st.error(message)

            

                
    with register_tab:
        
        if "registration_secret" not in st.session_state:
            st.session_state.registration_secret = None
        
        with st.form("register_form"):
            
            new_name = st.text_input("Choose a username")
            
            new_password = st.text_input("Choose a password (8+ characters,one upper case, one lower case, one number and one special character)", type="password")
            
            confirm = st.text_input("Confirm password", type="password")

            security_question=st.text_input(
                "Creat your security question")

            security_answer=st.text_input(
                "Enter you security answer", type="password"
            )
            
            registered = st.form_submit_button("Continue")
        
        if registered:
            st.write("Continue button clicked!")
            
            if new_password != confirm:
                st.error("The two passwords do not match.")

            elif new_name.strip() == "":
                st.error("Username cannot be empty.")

            elif len(new_password) < 8:
                st.error("Password must be at least 8 characters")


            elif not is_valid_password(new_password):
                st.error(
            "Password must contain at least 8 characters, "
            "one uppercase letter, one lowercase letter, "
            "one number and one special character.")


            elif security_question.strip() == "":
                st.error("Security question cannot be empty")

            elif security_answer.strip() == "":
                st.error("Security answer cannot be empty")
            
            
            else:
                st.session_state["registration_name"]=new_name.strip()
                st.session_state["registration_password"]=new_password
                st.session_state["registration_security_question"] = security_question.strip()
                st.session_state["registration_security_answer"]=security_answer.strip().lower()
                st.session_state["registration_secret"]=generate_secret()

                st.rerun()
        
        
        if st.session_state.registration_secret:

            secret=st.session_state.registration_secret

            username=st.session_state.registration_name

            

            st.subheader("Set up Two-Factor Authentication")

            qr_image = generate_qr_code(username,secret)

            st.image(qr_image)


            st.write("Scan this QR code using Google Authentication ")


            code=st.text_input("Enter your 6-digit code")

            if st.button("Verify and Register"):

                if verify_code(secret, code):
                    st.write("Security answer:", st.session_state.registration_security_answer)
                    ok, message = register_user(conn,
                          st.session_state.registration_name,
                            st.session_state.registration_password,
                           secret,
                           st.session_state.registration_security_question,st.session_state.registration_security_answer )
                                                    
                    if ok:
                        st.success(message)

                        st.session_state.registration_secret= None
                            
                        st.session_state.name= None
                            
                        st.session_state.registration_password = None

                        st.session_state.registration_security_question= None

                        st.session_state.registration_security_answer=None

                    else:
                            st.error(message)

                else:
                    st.error("Invalid authentication code")
                
                
            
    with forgot_tab:

        st.subheader("Reset your password")


        if st.session_state.recovery_username is None:


            with st.form("recovery_username_form"):

                username=st.text_input("Enter your username")

                submitted = st.form_submit_button("Continue")

            if submitted:

                question = get_security_question(conn,username)
                st.write("Retrieved question:", question)

                if question is not None:

                    st.session_state.recovery_username=username.strip()

                    st.session_state.recovery_question= question

                    st.rerun()

                else:
                    st.error("Unable to find an account with that username")

        elif not st.session_state.recovery_verified:

            st.info(st.session_state.recovery_question)

            with st.form("security_answer_form"):

                answer=st.text_input("Enter your security answer",type="password")


                submitted=st.form_submit_button("Verify Answer")

            if submitted:

                correct=verify_security_answer(conn,st.session_state.recovery_username,answer)

                if correct:

                    st.session_state.recovery_verified = True

                    st.success("Security answer verified!")

                    st.rerun()

                else:
                        st.error("Incorrect security answer")
        else:
            st.success("You can now create a neew password.")

            with st.form("reset_password_form"):

                new_password=st.text_input("New password",type="password")

                confirm_password=st.text_input("Confirm new password",type="password")

                submitted=st.form_submit_button("Reset Password")

            if submitted:
                if new_password !=confirm_password:

                    st.error("passwords do not match")

                elif not is_valid_password(new_password):

                    st.error(
                    "Password must contain at least 8 characters, "
                    "one uppercase letter, one lowercase letter, "
                    "one number and one special character."
                )
                else:
                    reset_password(conn,st.session_state.recovery_username,new_password)

                    st.success("Password successfully reset!"
                                   "You can now log  in.")

                    st.session_state.recovery_username= None

                    st.session_state.recovery_question = None

                    st.session_state.recovery_verified= False 

                    st.rerun()
                        


       
                
                
conn.close()