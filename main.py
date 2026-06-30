from core.context import AppContext
from core.app import ForgeApp

def main():
    context = AppContext()
    app = ForgeApp(context)
    app.run()

if __name__ == "__main__":
    main()
