"""
CLI Chat Client - Interactive Command Line Interface
Features: Menu system, real-time messaging, search, history, undo/redo
"""

import socket
import threading
import json
import sys
import os


class ChatClient:
    """
    CLI Chat Client with interactive menu.
    """
    
    def __init__(self, host='127.0.0.1', port=5555):
        """
        Initialize chat client.
        
        Args:
            host: Server host
            port: Server port
        """
        self.host = host
        self.port = port
        self.socket = None
        self.username = None
        self.running = False
        self.connected = False
    
    def connect(self, username):
        """
        Connect to server.
        
        Args:
            username: Username to join with
            
        Returns:
            True if connected successfully
        """
        try:
            # Create socket
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.connect((self.host, self.port))
            
            self.username = username
            self.running = True
            
            # Send JOIN command
            self.send_command("JOIN", {"username": username})
            
            # Start receive thread
            receive_thread = threading.Thread(target=self.receive_messages, daemon=True)
            receive_thread.start()
            
            return True
        
        except Exception as e:
            print(f"\n[ERROR] Connection failed: {e}")
            return False
    
    def send_command(self, command, data=None):
        """
        Send command to server.
        
        Args:
            command: Command name
            data: Additional data dictionary
        """
        try:
            message = {"command": command}
            if data:
                message.update(data)
            
            # Serialize to JSON
            json_str = json.dumps(message)
            json_bytes = json_str.encode('utf-8')
            
            # Send with length prefix
            length = len(json_bytes)
            header = length.to_bytes(4, byteorder='big')
            
            self.socket.sendall(header + json_bytes)
        
        except Exception as e:
            print(f"\n[ERROR] Send failed: {e}")
            self.running = False
    
    def receive_messages(self):
        """Receive messages from server (runs in separate thread)."""
        while self.running:
            try:
                # Read 4-byte length header
                header = b''
                while len(header) < 4:
                    chunk = self.socket.recv(4 - len(header))
                    if not chunk:
                        self.running = False
                        return
                    header += chunk
                
                length = int.from_bytes(header, byteorder='big')
                
                # Read message data
                data = b''
                while len(data) < length:
                    chunk = self.socket.recv(length - len(data))
                    if not chunk:
                        self.running = False
                        return
                    data += chunk
                
                # Deserialize and handle
                json_str = data.decode('utf-8')
                message = json.loads(json_str)
                self.handle_message(message)
            
            except Exception as e:
                if self.running:
                    print(f"\n[ERROR] Receive failed: {e}")
                self.running = False
    
    def handle_message(self, message):
        """
        Handle incoming message from server.
        
        Args:
            message: Message dictionary
        """
        msg_type = message.get("type", "")
        content = message.get("content", "")
        
        if msg_type == "success":
            print(f"\n✓ {content}")
            self.connected = True
        
        elif msg_type == "error":
            print(f"\n✗ ERROR: {content}")
        
        elif msg_type == "system":
            timestamp = message.get("timestamp", "")
            print(f"\n[{timestamp}] *** {content} ***")
        
        elif msg_type == "broadcast":
            sender = message.get("sender", "")
            timestamp = message.get("timestamp", "")
            print(f"\n[{timestamp}] {sender}: {content}")
        
        elif msg_type == "private":
            sender = message.get("sender", "")
            timestamp = message.get("timestamp", "")
            print(f"\n[{timestamp}] [Private from {sender}] {content}")
        
        elif msg_type == "user_list":
            print(f"\n{content}")
        
        elif msg_type == "search_results":
            print(f"\n{content}")
        
        elif msg_type == "search_result":
            print(f"  {content}")
        
        elif msg_type == "history_header":
            print(f"\n{content}")
        
        elif msg_type == "history_item":
            print(f"  {content}")
        
        elif msg_type == "activity_header":
            print(f"\n{content}")
        
        elif msg_type == "activity_item":
            print(f"  {content}")
        
        # Re-display prompt if connected
        if self.connected:
            self.display_prompt()
    
    def display_prompt(self):
        """Display input prompt."""
        sys.stdout.write(f"\n{self.username}> ")
        sys.stdout.flush()
    
    def send_message(self, content):
        """Send broadcast message."""
        self.send_command("MESSAGE", {"content": content})
    
    def send_private(self, recipient, content):
        """Send private message."""
        self.send_command("PRIVATE", {
            "recipient": recipient,
            "content": content
        })
    
    def list_users(self):
        """Request list of active users."""
        self.send_command("LIST_USERS")
    
    def search_messages(self, pattern):
        """Search in chat history."""
        self.send_command("SEARCH", {"pattern": pattern})
    
    def get_history(self, count=20):
        """Get chat history."""
        self.send_command("HISTORY", {"count": count})
    
    def undo_action(self):
        """Undo last action."""
        self.send_command("UNDO")
    
    def get_activity(self):
        """Get activity log."""
        self.send_command("ACTIVITY")
    
    def disconnect(self):
        """Disconnect from server."""
        if self.socket and self.running:
            self.send_command("DISCONNECT")
            self.running = False
            self.connected = False
            
            try:
                self.socket.close()
            except:
                pass
            
            print("\n✓ Disconnected from server")
    
    def print_banner(self):
        """Print client banner."""
        self.clear_screen()
        print("=" * 70)
        print("                   CLI CHAT APPLICATION")
        print("=" * 70)
        print()
    
    def clear_screen(self):
        """Clear terminal screen."""
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def print_menu(self):
        """Print main menu."""
        print("\n" + "=" * 70)
        print("                         MAIN MENU")
        print("=" * 70)
        print()
        print("  1. Send Message (Broadcast)")
        print("  2. Send Private Message")
        print("  3. List Active Users")
        print("  4. Search in Chat")
        print("  5. View Chat History")
        print("  6. View My Activity")
        print("  7. Undo Last Action")
        print("  8. Help")
        print("  9. Disconnect")
        print()
        print("  Or type your message directly to broadcast")
        print("=" * 70)
    
    def print_help(self):
        """Print help information."""
        print("\n" + "=" * 70)
        print("                           HELP")
        print("=" * 70)
        print()
        print("  COMMANDS:")
        print("  ---------")
        print("  /menu              - Show main menu")
        print("  /msg <user> <text> - Send private message")
        print("  /users             - List active users")
        print("  /search <text>     - Search in chat history (KMP)")
        print("  /history [count]   - View chat history (default: 20)")
        print("  /activity          - View your activity log")
        print("  /undo              - Undo last action")
        print("  /help              - Show this help")
        print("  /quit              - Disconnect and exit")
        print()
        print("  FEATURES:")
        print("  ---------")
        print("  ✓ Real-time messaging with Queue (FIFO)")
        print("  ✓ Active user list with HashMap")
        print("  ✓ Chat history with Doubly Linked List")
        print("  ✓ Undo/Redo with Stack")
        print("  ✓ Search with KMP Algorithm")
        print()
        print("  Simply type a message and press Enter to broadcast to all users.")
        print("=" * 70)
    
    def run_interactive(self):
        """Run interactive CLI mode."""
        self.print_banner()
        
        # Get connection details
        print("  Connect to Chat Server")
        print("  " + "-" * 22)
        print()
        
        host = input("  Server host [127.0.0.1]: ").strip() or '127.0.0.1'
        port_input = input("  Server port [5555]: ").strip()
        port = int(port_input) if port_input else 5555
        
        username = input("  Your username: ").strip()
        
        if not username:
            print("\n✗ Username cannot be empty")
            return
        
        # Update connection details
        self.host = host
        self.port = port
        
        # Connect
        print(f"\n→ Connecting to {host}:{port}...")
        
        if not self.connect(username):
            return
        
        # Wait for connection confirmation
        import time
        time.sleep(0.5)
        
        if not self.connected:
            print("\n✗ Failed to connect")
            return
        
        # Show menu
        self.print_menu()
        
        # Main interaction loop
        try:
            while self.running and self.connected:
                self.display_prompt()
                user_input = input().strip()
                
                if not user_input:
                    continue
                
                # Handle commands
                if user_input.startswith('/'):
                    self.handle_command(user_input)
                elif user_input.isdigit() and 1 <= int(user_input) <= 9:
                    self.handle_menu_choice(int(user_input))
                else:
                    # Regular message
                    self.send_message(user_input)
        
        except KeyboardInterrupt:
            print("\n\n[INTERRUPT] Disconnecting...")
        except EOFError:
            print("\n\n[EOF] Disconnecting...")
        finally:
            self.disconnect()
    
    def handle_command(self, command):
        """
        Handle slash commands.
        
        Args:
            command: Command string starting with /
        """
        parts = command.split(maxsplit=2)
        cmd = parts[0].lower()
        
        if cmd == '/quit' or cmd == '/exit':
            self.running = False
        
        elif cmd == '/menu':
            self.print_menu()
        
        elif cmd == '/help':
            self.print_help()
        
        elif cmd == '/users':
            self.list_users()
        
        elif cmd == '/msg' or cmd == '/pm':
            if len(parts) < 3:
                print("\n✗ Usage: /msg <username> <message>")
            else:
                recipient = parts[1]
                message = parts[2]
                self.send_private(recipient, message)
        
        elif cmd == '/search':
            if len(parts) < 2:
                print("\n✗ Usage: /search <text>")
            else:
                pattern = ' '.join(parts[1:])
                self.search_messages(pattern)
        
        elif cmd == '/history':
            count = 20
            if len(parts) >= 2:
                try:
                    count = int(parts[1])
                except:
                    pass
            self.get_history(count)
        
        elif cmd == '/activity':
            self.get_activity()
        
        elif cmd == '/undo':
            self.undo_action()
        
        else:
            print(f"\n✗ Unknown command: {cmd}")
            print("  Type /help for available commands")
    
    def handle_menu_choice(self, choice):
        """
        Handle numeric menu choice.
        
        Args:
            choice: Menu option number
        """
        if choice == 1:
            # Send message
            message = input("  Message: ").strip()
            if message:
                self.send_message(message)
        
        elif choice == 2:
            # Private message
            recipient = input("  Recipient: ").strip()
            message = input("  Message: ").strip()
            if recipient and message:
                self.send_private(recipient, message)
        
        elif choice == 3:
            # List users
            self.list_users()
        
        elif choice == 4:
            # Search
            pattern = input("  Search for: ").strip()
            if pattern:
                self.search_messages(pattern)
        
        elif choice == 5:
            # History
            count_input = input("  Number of messages [20]: ").strip()
            count = int(count_input) if count_input else 20
            self.get_history(count)
        
        elif choice == 6:
            # Activity
            self.get_activity()
        
        elif choice == 7:
            # Undo
            self.undo_action()
        
        elif choice == 8:
            # Help
            self.print_help()
        
        elif choice == 9:
            # Disconnect
            self.running = False


def main():
    """Main entry point."""
    client = ChatClient()
    
    try:
        client.run_interactive()
    except Exception as e:
        print(f"\n[ERROR] Client error: {e}")
    finally:
        if client.connected:
            client.disconnect()


if __name__ == "__main__":
    main()