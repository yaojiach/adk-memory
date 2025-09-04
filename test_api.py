from datetime import datetime
from time import sleep
from google.cloud import aiplatform_v1beta1
import vertexai
from vertexai import agent_engines


LOCATION = "us-central1"
AGENT_ENGINE_NAME = (
    "projects/492698704764/locations/us-central1/reasoningEngines/4858636330025877504"
)

vertexai.init(
    project="sandbox-jiachenyao",  # Your project ID.
    location=LOCATION,  # Your cloud region.
    staging_bucket="gs://sandbox-jiachenyao-agent-engine-staging",  # Your staging bucket.
)

client = vertexai.Client(
    project="sandbox-jiachenyao",
    location="us-central1",
)  # type: ignore

agent_engine = agent_engines.get(AGENT_ENGINE_NAME)

sessions_client = aiplatform_v1beta1.SessionServiceClient(
    client_options={"api_endpoint": f"https://{LOCATION}-aiplatform.googleapis.com"},
    transport="rest",
)


session_lro = sessions_client.create_session(
    parent=AGENT_ENGINE_NAME,
    session=aiplatform_v1beta1.Session(user_id="manual_user"),
)

session_name = "/".join(session_lro.operation.name.split("/")[0:-2])

sleep(5)  # Wait for session to be ready.

event = aiplatform_v1beta1.SessionEvent(
    author="model",  # Required by Sessions.
    invocation_id="1",  # Required by Sessions.
    timestamp=datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ"),  # Required by Sessions.
    content=aiplatform_v1beta1.Content(
        role="model",
        parts=[aiplatform_v1beta1.Part(text="你喜欢吃什么？")],
    ),
)

sessions_client.append_event(name=session_name, event=event)

event = aiplatform_v1beta1.SessionEvent(
    author="user",  # Required by Sessions.
    invocation_id="1",  # Required by Sessions.
    timestamp=datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ"),  # Required by Sessions.
    content=aiplatform_v1beta1.Content(
        role="user",
        parts=[aiplatform_v1beta1.Part(text="我最喜欢的食物是火锅")],
    ),
)

sessions_client.append_event(name=session_name, event=event)

client.agent_engines.generate_memories(
    name=agent_engine.gca_resource.name,
    vertex_session_source={"session": session_name},
)

memory = client.agent_engines.create_memory(
    name=agent_engine.gca_resource.name,
    fact="我今年25岁",
    scope={"user_id": "manual_user"},
)


retrieved_memories = list(
    client.agent_engines.retrieve_memories(
        name=agent_engine.gca_resource.name,
        scope={"user_id": "manual_user"},
        # similarity_search_params={
        #     "search_query": "what's my name",
        #     "top_k": 3,
        # },
    )
)

print("Retrieved Memories:")
for memory in retrieved_memories:
    print(memory)
