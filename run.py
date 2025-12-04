from app import create_app

clinic_app = create_app()

if __name__ == '__main__':
    clinic_app.run(debug=True, port=5000)
