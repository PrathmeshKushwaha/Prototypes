"""
CLI Chat Server - Enhanced with Custom Data Structures
Features: Queue messaging, HashMap users, DLL history, Stack activities, KMP search
"""

import socket
import threading
import json
import time
from datetime import datetime
from data_structures import Queue, HashMap, DoublyLinkedList, Stack, KMPSearch


class ChatMessage:
    """Represents a chat message."""
    
    def __init__(self, sender, content, msg_type="broadcast", recipient=None):
        """
        Create a chat message.
        
        Args:
            sender: Username of sender
            content: Message content
            msg_type: Type (broadcast/private/system)
            recipient: Recipient for private messages
        """
        self.sender = sender
        self.content = content
        self.msg_type = msg_type
        self.recipient = recipient
        self.timestamp = datetime.now().strftime("%H:%M:%S")
    
    def to_dict(self):
        """Convert to dictionary for transmission."""
        return {
            "sender": self.sender,
            "content": self.content,
            "type": self.msg_type,
            "recipient": self.recipient,
            "timestamp": self.timestamp
        }
    
    def format_display(self):
        """Format message for display."""
        if self.msg_type == "system":
            return f"[{self.timestamp}] *** {self.content} ***"
        elif self.msg_type == "private":
            return f"[{self.timestamp}] [Private from {self.sender}] {self.content}"
        else:
            return f"[{self.timestamp}] {self.sender}: {self.content}"
    
    @staticmethod
    def from_dict(data):
        """Create message from dictionary."""
        msg = ChatMessage(
            data.get("sender", ""),
            data.get("content", ""),
            data.get("type", "broadcast"),
            data.get("recipient")
        )
        if "timestamp" in data:
            msg.timestamp = data["timestamp"]
        return msg


class ClientHandler:
    """Handles individual client connection."""
    
    def __init__(self, socket_conn, address, server):
        """
        Initialize client handler.
        
        Args:
            socket_conn: Client socket
            address: Client address
            server: Reference to server
        """
        self.socket = socket_conn
        self.address = address
        self.server = server
        self.username = None
        self.running = True
        
        # Activity stack for undo/redo
        self.activity_stack = Stack(max_size=50)
        self.undo_stack = Stack(max_size=50)
    
    def send_message(self, message):
        """
        Send message to client.
        
        Args:
            message: ChatMessage object or dict
        """
        try:
            if isinstance(message, ChatMessage):
                data = message.to_dict()
            else:
                data = message
            
            # Serialize to JSON
            json_str = json.dumps(data)
            json_bytes = json_str.encode('utf-8')
            
            # Send with length prefix (4 bytes)
            length = len(json_bytes)
            header = length.to_bytes(4, byteorder='big')
            
            self.socket.sendall(header + json_bytes)
            return True
        except Exception as e:
            print(f"Error sending to {self.username}: {e}")
            return False
    
    def receive_message(self):
        """
        Receive message from client.
        
        Returns:
            Dictionary with message data or None
        """
        try:
            # Read 4-byte length header
            header = b''
            while len(header) < 4:
                chunk = self.socket.recv(4 - len(header))
                if not chunk:
                    return None
                header += chunk
            
            length = int.from_bytes(header, byteorder='big')
            
            # Read message data
            data = b''
            while len(data) < length:
                chunk = self.socket.recv(length - len(data))
                if not chunk:
                    return None
                data += chunk
            
            # Deserialize JSON
            json_str = data.decode('utf-8')
            return json.loads(json_str)
        
        except Exception as e:
            print(f"Error receiving from {self.username}: {e}")
            return None
    
    def handle(self):
        """Main handler loop for client."""
        try:
            while self.running:
                data = self.receive_message()
                
                if data is None:
                    break
                
                # Process message
                self.server.process_client_message(self, data)
        
        except Exception as e:
            print(f"Error handling {self.username}: {e}")
        
        finally:
            self.cleanup()
    
    def cleanup(self):
        """Clean up client connection."""
        if self.username:
            self.server.remove_client(self.username)
        
        try:
            self.socket.close()
        except:
            pass
        
        self.running = False


class ChatServer:
    """
    Main chat server with custom data structures.
    
    Data Structures Used:
    - Queue: For FIFO message processing
    - HashMap: For active user list
    - DoublyLinkedList: For chat history
    - Stack: For undo/redo functionality
    - KMP: For searching in chat
    """
    
    def __init__(self, host='127.0.0.1', port=5555):
        """
        Initialize chat server.
        
        Args:
            host: Server host
            port: Server port
        """
        self.host = host
        self.port = port
        
        # Custom data structures
        self.message_queue = Queue()              # FIFO message queue
        self.active_users = HashMap(capacity=100) # Active user map
        self.chat_history = DoublyLinkedList()    # Chat history
        self.activity_log = Stack(max_size=100)   # Activity log
        
        # Server socket
        self.server_socket = None
        self.running = False
        
        # Thread locks
        self.queue_lock = threading.Lock()
        self.users_lock = threading.Lock()
        self.history_lock = threading.Lock()
        self.activity_lock = threading.Lock()
    
    def start(self):
        """Start the server."""
        try:
            # Create server socket
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.server_socket.bind((self.host, self.port))
            self.server_socket.listen(5)
            
            self.running = True
            
            # Print startup banner
            self.print_banner()
            
            # Start message processor thread
            processor_thread = threading.Thread(target=self.process_message_queue, daemon=True)
            processor_thread.start()
            
            # Accept client connections
            self.accept_connections()
        
        except Exception as e:
            print(f"\n[ERROR] Server failed to start: {e}")
        finally:
            self.shutdown()
    
    def print_banner(self):
        """Print server startup banner."""
        print("\n" + "="*60)
        print("           CLI CHAT SERVER - STARTED")
        print("="*60)
        print(f"  Host: {self.host}")
        print(f"  Port: {self.port}")
        print("\n  Data Structures:")
        print("    ✓ Queue (FIFO) - Real-time messaging")
        print("    ✓ HashMap - Active user list")
        print("    ✓ Doubly Linked List - Chat history")
        print("    ✓ Stack - Activity tracking (undo/redo)")
        print("    ✓ KMP Algorithm - Search in chat")
        print("="*60)
        print("  Waiting for connections...\n")
    
    def accept_connections(self):
        """Accept incoming client connections."""
        while self.running:
            try:
                client_socket, address = self.server_socket.accept()
                
                # Create handler
                handler = ClientHandler(client_socket, address, self)
                
                # Start handler thread
                thread = threading.Thread(target=handler.handle, daemon=True)
                thread.start()
                
                print(f"[CONNECTION] New connection from {address}")
            
            except Exception as e:
                if self.running:
                    print(f"[ERROR] Accept connection: {e}")
    
    def process_client_message(self, handler, data):
        """
        Process message from client.
        
        Args:
            handler: ClientHandler instance
            data: Message data dictionary
        """
        command = data.get("command", "")
        
        if command == "JOIN":
            self.handle_join(handler, data)
        elif command == "MESSAGE":
            self.handle_message(handler, data)
        elif command == "PRIVATE":
            self.handle_private_message(handler, data)
        elif command == "LIST_USERS":
            self.handle_list_users(handler)
        elif command == "SEARCH":
            self.handle_search(handler, data)
        elif command == "HISTORY":
            self.handle_history(handler, data)
        elif command == "UNDO":
            self.handle_undo(handler)
        elif command == "ACTIVITY":
            self.handle_activity(handler)
        elif command == "DISCONNECT":
            handler.running = False
    
    def handle_join(self, handler, data):
        """Handle user joining the chat."""
        username = data.get("username", "").strip()
        
        if not username:
            handler.send_message({"type": "error", "content": "Username cannot be empty"})
            handler.running = False
            return
        
        with self.users_lock:
            if self.active_users.contains(username):
                handler.send_message({"type": "error", "content": "Username already taken"})
                handler.running = False
                return
            
            # Add user to active users
            handler.username = username
            self.active_users.put(username, handler)
        
        # Send success message
        handler.send_message({
            "type": "success",
            "content": f"Welcome to the chat, {username}!"
        })
        
        # Send recent chat history
        with self.history_lock:
            history = self.chat_history.get_all()
            recent = history[-20:] if len(history) > 20 else history
            
            for msg in recent:
                handler.send_message(msg.to_dict())
        
        # Broadcast join message
        join_msg = ChatMessage("System", f"{username} joined the chat", "system")
        self.enqueue_message(join_msg)
        
        # Log activity
        with self.activity_lock:
            self.activity_log.push({
                "action": "join",
                "username": username,
                "timestamp": datetime.now().strftime("%H:%M:%S")
            })
        
        print(f"[JOIN] {username} joined (Total users: {self.active_users.get_size()})")
    
    def handle_message(self, handler, data):
        """Handle broadcast message."""
        content = data.get("content", "").strip()
        
        if not content:
            return
        
        # Create message
        msg = ChatMessage(handler.username, content, "broadcast")
        
        # Add to user's activity stack
        handler.activity_stack.push({
            "action": "send",
            "message": msg.to_dict(),
            "timestamp": msg.timestamp
        })
        
        # Enqueue for processing
        self.enqueue_message(msg)
        
        # Log activity
        with self.activity_lock:
            self.activity_log.push({
                "action": "message",
                "username": handler.username,
                "content": content[:50],
                "timestamp": msg.timestamp
            })
    
    def handle_private_message(self, handler, data):
        """Handle private message."""
        recipient = data.get("recipient", "").strip()
        content = data.get("content", "").strip()
        
        if not recipient or not content:
            return
        
        with self.users_lock:
            recipient_handler = self.active_users.get(recipient)
        
        if recipient_handler is None:
            handler.send_message({
                "type": "error",
                "content": f"User '{recipient}' not found"
            })
            return
        
        # Create private message
        msg = ChatMessage(handler.username, content, "private", recipient)
        
        # Send to recipient
        recipient_handler.send_message(msg.to_dict())
        
        # Confirm to sender
        handler.send_message({
            "type": "system",
            "content": f"Private message sent to {recipient}",
            "timestamp": msg.timestamp
        })
        
        # Add to sender's activity
        handler.activity_stack.push({
            "action": "private",
            "recipient": recipient,
            "message": content[:50],
            "timestamp": msg.timestamp
        })
        
        print(f"[PRIVATE] {handler.username} -> {recipient}")
    
    def handle_list_users(self, handler):
        """Handle list users request."""
        with self.users_lock:
            users = self.active_users.keys()
        
        user_list = ", ".join(users) if users else "No users online"
        
        handler.send_message({
            "type": "user_list",
            "content": f"Active users ({len(users)}): {user_list}",
            "users": users
        })
    
    def handle_search(self, handler, data):
        """Handle search in chat history using KMP."""
        pattern = data.get("pattern", "").strip()
        
        if not pattern:
            handler.send_message({
                "type": "error",
                "content": "Search pattern cannot be empty"
            })
            return
        
        results = []
        
        with self.history_lock:
            messages = self.chat_history.get_all()
        
        # Search using KMP algorithm
        for msg in messages:
            text = msg.content.lower()
            indices = KMPSearch.search_case_insensitive(text, pattern)
            
            if indices:
                results.append(msg)
        
        # Send results
        if results:
            handler.send_message({
                "type": "search_results",
                "content": f"Found {len(results)} message(s) matching '{pattern}'",
                "count": len(results)
            })
            
            for msg in results:
                handler.send_message({
                    "type": "search_result",
                    "content": msg.format_display()
                })
        else:
            handler.send_message({
                "type": "search_results",
                "content": f"No messages found matching '{pattern}'",
                "count": 0
            })
        
        print(f"[SEARCH] {handler.username} searched for '{pattern}' - {len(results)} results")
    
    def handle_history(self, handler, data):
        """Handle history request."""
        count = data.get("count", 20)
        
        with self.history_lock:
            messages = self.chat_history.get_all()
        
        # Get recent messages
        recent = messages[-count:] if len(messages) > count else messages
        
        handler.send_message({
            "type": "history_header",
            "content": f"--- Last {len(recent)} messages ---"
        })
        
        for msg in recent:
            handler.send_message({
                "type": "history_item",
                "content": msg.format_display()
            })
    
    def handle_undo(self, handler):
        """Handle undo last action."""
        activity = handler.activity_stack.pop()
        
        if activity is None:
            handler.send_message({
                "type": "system",
                "content": "No action to undo"
            })
            return
        
        # Move to undo stack
        handler.undo_stack.push(activity)
        
        # Notify user
        action = activity.get("action", "unknown")
        handler.send_message({
            "type": "system",
            "content": f"Undid last action: {action}"
        })
        
        print(f"[UNDO] {handler.username} undid action: {action}")
    
    def handle_activity(self, handler):
        """Handle activity log request."""
        activities = handler.activity_stack.get_all()
        
        if not activities:
            handler.send_message({
                "type": "system",
                "content": "No activities recorded"
            })
            return
        
        handler.send_message({
            "type": "activity_header",
            "content": f"--- Your last {len(activities)} activities ---"
        })
        
        for i, activity in enumerate(reversed(activities), 1):
            action = activity.get("action", "unknown")
            timestamp = activity.get("timestamp", "")
            content = f"{i}. [{timestamp}] {action}"
            
            if action == "send":
                msg_content = activity.get("message", {}).get("content", "")
                content += f": {msg_content[:30]}..."
            elif action == "private":
                recipient = activity.get("recipient", "")
                content += f" to {recipient}"
            
            handler.send_message({
                "type": "activity_item",
                "content": content
            })
    
    def enqueue_message(self, message):
        """
        Add message to queue for processing.
        
        Args:
            message: ChatMessage object
        """
        with self.queue_lock:
            self.message_queue.enqueue(message)
    
    def process_message_queue(self):
        """Process messages from queue (runs in separate thread)."""
        while self.running:
            message = None
            
            with self.queue_lock:
                if not self.message_queue.is_empty():
                    message = self.message_queue.dequeue()
            
            if message:
                self.broadcast_message(message)
            else:
                time.sleep(0.01)  # Prevent busy waiting
    
    def broadcast_message(self, message):
        """
        Broadcast message to all users.
        
        Args:
            message: ChatMessage object
        """
        # Add to history
        with self.history_lock:
            self.chat_history.append(message)
        
        # Send to all users
        with self.users_lock:
            handlers = self.active_users.values()
        
        for handler in handlers:
            handler.send_message(message.to_dict())
    
    def remove_client(self, username):
        """Remove client from active users."""
        with self.users_lock:
            if self.active_users.remove(username):
                print(f"[DISCONNECT] {username} left (Total users: {self.active_users.get_size()})")
                
                # Broadcast leave message
                leave_msg = ChatMessage("System", f"{username} left the chat", "system")
                self.enqueue_message(leave_msg)
                
                # Log activity
                with self.activity_lock:
                    self.activity_log.push({
                        "action": "leave",
                        "username": username,
                        "timestamp": datetime.now().strftime("%H:%M:%S")
                    })
    
    def shutdown(self):
        """Shutdown server gracefully."""
        print("\n[SHUTDOWN] Closing server...")
        self.running = False
        
        # Close all client connections
        with self.users_lock:
            handlers = self.active_users.values()
            for handler in handlers:
                try:
                    handler.socket.close()
                except:
                    pass
        
        # Close server socket
        if self.server_socket:
            try:
                self.server_socket.close()
            except:
                pass
        
        print("[SHUTDOWN] Server closed")


def main():
    """Main entry point."""
    server = ChatServer(host='127.0.0.1', port=5555)
    
    try:
        server.start()
    except KeyboardInterrupt:
        print("\n\n[INTERRUPT] Received shutdown signal")
    finally:
        server.shutdown()


if __name__ == "__main__":
    main()