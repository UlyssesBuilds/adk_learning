# session.py to create our env variables to use agentsd in our app
import asyncio

from dotenv import load_dotenv
from google.adk.runners import Runner
from google.adk.sessions import DatabaseSessionService
from google.adk.sessions import DatabaseSessionService # allows memory
from google.genai import types
from reminder_agent import reminder_agent
from utils import call_agent_async


load_dotenv()

# create a db service (persistent memory)
# SQLite for now
db_url = "sqlite:///./db.db"
session_service = DatabaseSessionService(db_url=db_url)

# define intial state when creating a new session
initial_state = {
    "user_name": "Ulysses",
    "reminders": [],
}

async def main_async():
    APP_NAME = "memory_agent"
    USER_ID = "ulysses"

    # Check if there is an existing session for this user
    # .list_sessions() looks up for specific app and user to see all sessions
    existing_session = await session_service.list_sessions( 
        app_name=APP_NAME,
        user_id=USER_ID, 
    )

    

    # if there's an existing session, use it, else create new
    if existing_session and len(existing_session.sessions) > 0:
        # pull out  most recent sessions
        SESSION_ID = existing_session.sessions[0].id
        print (f"continuing existing session: {SESSION_ID}")
    else:
        # create a new session with inital state
        new_session = await session_service.create_session(
            app_name=APP_NAME,
            user_id=USER_ID,
    
            state=initial_state,
        )
        SESSION_ID = new_session.id
        print(f"Created new session: {SESSION_ID}")

    # 3. initate runner with agents and session
    runner = Runner(
        agent=reminder_agent,
        app_name=APP_NAME,
        session_service=session_service,
    )

    # === Interactive conversation loop
    # Mock way to creating a message
    # role is who is responible for sending message 
    # parts is the raw text you are passing
    print("Welcome to Memory agent Chat")
    print("your reminders will be remembered across chats")
    print("Type exit or quit to end")
    
    while True:
        # Get user input
        user_input = input("You: ")

        # Check if user wants to exit
        if user_input.lower() in ["exit", "quit"]:
            print("Ending conversation. Your data has been saved to the database.")
            break

        # Process the user query through the agent
        await call_agent_async(runner, USER_ID, SESSION_ID, user_input)


# === Run the async main function ===
if __name__ == "__main__":
    asyncio.run(main_async())