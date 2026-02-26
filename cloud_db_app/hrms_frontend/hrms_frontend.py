import reflex as rx
import requests
import os

# Get the API URL from environment or default to local
API_URL = os.getenv("API_URL", "http://localhost:8000")

class State(rx.State):
    users: list[dict] = []

    def fetch_employees(self):
        """Standard GET request to our FastAPI backend"""
        try:
            resp = requests.get(f"{API_URL}/employees")
            self.users = resp.json()
        except:
            print("Backend unreachable")

def index():
    return rx.center(
        rx.vstack(
            rx.heading("Cloud HRMS Dashboard", size="7"),
            rx.button("Refresh Workforce", on_click=State.fetch_employees, color_scheme="blue"),
            
            # Dynamic Table: Renders a row for every employee in our State
            rx.table.root(
                rx.table.header(
                    rx.table.row(
                        rx.table.column_header_cell("Name"),
                        rx.table.column_header_cell("Role"),
                        rx.table.column_header_cell("Dept")
                    )
                ),
                rx.table.body(
                    rx.foreach(State.users, lambda u: rx.table.row(
                        rx.table.cell(u["full_name"]),
                        rx.table.cell(u["job_role"]),
                        rx.table.cell(u["department"])
                    ))
                ),
                width="100%"
            ),
            align="center",
            spacing="5",
            padding="2em"
        )
    )

app = rx.App()
app.add_page(index)