import reflex as rx

config = rx.Config(
    app_name="hrms_frontend",
    # This ensures the frontend knows where the backend lives
    api_url="http://localhost:8000", 
)