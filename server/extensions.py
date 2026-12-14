from flask_socketio import SocketIO

# one shared WebSocket object, so the chat and the booking routes can both use it
socketio = SocketIO()
