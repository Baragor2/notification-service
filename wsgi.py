from app import create_app

application = create_app()
app = application

if __name__ == "__main__":
    import os

    app.run(
        host=os.environ.get("API_HOST", "0.0.0.0"), port=int(os.environ.get("API_PORT", "8000"))
    )
