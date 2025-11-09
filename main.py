from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from controllers import auth, tasks, messages, users, proposals, chats, contracts, reviews, comments, feedback

# import os
# if os.getenv("DEBUG", "false").lower() == "true":
#     import debugpy
#     debugpy.listen(("0.0.0.0", 5678))
#     print("✅ Waiting for debugger...")
#     debugpy.wait_for_client()


app = FastAPI(title="Freelance App API", version="1.0.0")

# CORS middleware for mobile app
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific mobile app origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(tasks.router, prefix="/tasks", tags=["tasks"])
app.include_router(messages.router, prefix="/messages", tags=["messages"])
app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(users.router, prefix="/users", tags=["users"])
app.include_router(proposals.router, prefix="/proposals", tags=["proposals"])
app.include_router(chats.router, prefix="/chats", tags=["chats"])
app.include_router(contracts.router, prefix="/contracts", tags=["contracts"])
app.include_router(reviews.router, prefix="/reviews", tags=["reviews"])
app.include_router(comments.router, prefix="/comments", tags=["comments"])
app.include_router(feedback.router, prefix="/feedback", tags=["feedback"])
