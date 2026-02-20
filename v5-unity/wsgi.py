import sys
import os

# Add the current directory to the path so flask_server can be imported
sys.path.insert(0, os.path.dirname(__file__))

from flask_server import app as application

if __name__ == "__main__":
    application.run()
