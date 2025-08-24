# session.py to create our env variables to use agentsd in our app
import uuid
import asyncio
from dotenv import load_dotenv
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
from question_answering_agent import question_answering_agent


async def main():
    load_dotenv()

    # create a new session service (in memory so closing app will lose state)
    # we can change 
    session_service_stateful = InMemorySessionService()
    # initial dict data hard coded to pass to memory
    initial_state = {
        "user_name": "Ulysses",
        "user_preferences": """
            I am a software engineer with a focus on AI and machine learning.
            I like running
            My favorite TV show is Mr Robot.
            Love to travel and explore new places.
        """
    }

    # variables to create a new session
    APP_NAME = "Ulysses_bot"
    USER_ID = "ulysses"
    SESSION_ID = str(uuid.uuid4())
    # await / async to creating the session
    await session_service_stateful.create_session(
        app_name=APP_NAME,
        user_id=USER_ID,
        session_id=SESSION_ID,
        state=initial_state,
    )

    print(f"Session ID: {SESSION_ID}")

    # initate runner with agents and session
    runner = Runner(
        agent=question_answering_agent,
        app_name=APP_NAME,
        session_service=session_service_stateful,
    )

    # Mock way to creating a message
    # role is who is responible for sending message 
    # parts is the raw text you are passing
    new_message = types.Content(
        role="user", parts=[types.Part(text="What is Ulysses's favorite TV show?")]
    )

    # let runner run
    async for event in runner.run_async(
        user_id=USER_ID,
        session_id=SESSION_ID,
        new_message=new_message,
    ): #if this is the final content / response log it so I can see it
        if event.is_final_response() and event.content and event.content.parts:
            print(f"Final response: {event.content.parts[0].text}")

    # ✅ await get_session
    session = await session_service_stateful.get_session(
        app_name=APP_NAME, user_id=USER_ID, session_id=SESSION_ID
    )

    print("=== Final Session State ===")
    for key, value in session.state.items():
        print(f"{key}: {value}")

# === Run the async main function ===
if __name__ == "__main__":
    asyncio.run(main())