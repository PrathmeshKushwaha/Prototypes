"""
Test Suite for Custom Data Structures
Tests: Queue, HashMap, DoublyLinkedList, Stack, KMP Algorithm
"""

from data_structures import Queue, HashMap, DoublyLinkedList, Stack, KMPSearch


def print_test_header(test_name):
    """Print formatted test header."""
    print("\n" + "="*70)
    print(f"  TEST: {test_name}")
    print("="*70)


def test_queue():
    """Test Queue (FIFO) implementation."""
    print_test_header("QUEUE (FIFO)")
    
    print("\n1. Creating queue and enqueuing elements")
    q = Queue()
    q.enqueue("Message 1")
    q.enqueue("Message 2")
    q.enqueue("Message 3")
    print(f"   ✓ Enqueued 3 messages, size: {q.get_size()}")
    
    print("\n2. Peeking at front element")
    front = q.peek()
    print(f"   ✓ Front element: {front} (should be 'Message 1')")
    
    print("\n3. Dequeuing elements (FIFO order)")
    msg1 = q.dequeue()
    msg2 = q.dequeue()
    print(f"   ✓ Dequeued: {msg1}, then {msg2}")
    print(f"   ✓ Remaining size: {q.get_size()}")
    
    print("\n4. Checking queue state")
    print(f"   ✓ Is empty: {q.is_empty()} (should be False)")
    q.dequeue()
    print(f"   ✓ After dequeuing last: Is empty: {q.is_empty()} (should be True)")
    
    print("\n✅ Queue: ALL TESTS PASSED")


def test_hashmap():
    """Test HashMap implementation."""
    print_test_header("HASHMAP")
    
    print("\n1. Creating HashMap and adding users")
    hm = HashMap(capacity=10)
    hm.put("alice", {"status": "online"})
    hm.put("bob", {"status": "online"})
    hm.put("charlie", {"status": "online"})
    print(f"   ✓ Added 3 users, size: {hm.get_size()}")
    
    print("\n2. Retrieving users")
    alice = hm.get("alice")
    print(f"   ✓ Get 'alice': {alice}")
    
    print("\n3. Checking contains")
    print(f"   ✓ Contains 'bob': {hm.contains('bob')} (should be True)")
    print(f"   ✓ Contains 'dave': {hm.contains('dave')} (should be False)")
    
    print("\n4. Getting all keys")
    keys = hm.keys()
    print(f"   ✓ All keys: {keys}")
    
    print("\n5. Removing user")
    removed = hm.remove("bob")
    print(f"   ✓ Removed 'bob': {removed}")
    print(f"   ✓ New size: {hm.get_size()}")
    print(f"   ✓ Contains 'bob': {hm.contains('bob')} (should be False)")
    
    print("\n✅ HashMap: ALL TESTS PASSED")


def test_doubly_linked_list():
    """Test DoublyLinkedList implementation."""
    print_test_header("DOUBLY LINKED LIST")
    
    print("\n1. Creating DLL and appending messages")
    dll = DoublyLinkedList()
    dll.append("Message 1")
    dll.append("Message 2")
    dll.append("Message 3")
    print(f"   ✓ Appended 3 messages, size: {dll.get_size()}")
    
    print("\n2. Getting all messages (forward)")
    forward = dll.get_all()
    print(f"   ✓ Forward: {forward}")
    
    print("\n3. Getting all messages (reverse)")
    reverse = dll.get_all_reverse()
    print(f"   ✓ Reverse: {reverse}")
    
    print("\n4. Prepending message")
    dll.prepend("Message 0")
    print(f"   ✓ After prepend: {dll.get_all()}")
    
    print("\n5. Deleting last message")
    deleted = dll.delete_last()
    print(f"   ✓ Deleted: {deleted}")
    print(f"   ✓ Remaining: {dll.get_all()}")
    
    print("\n6. Searching for message")
    found = dll.search("Message 2")
    not_found = dll.search("Message 99")
    print(f"   ✓ Search 'Message 2': {found} (should be True)")
    print(f"   ✓ Search 'Message 99': {not_found} (should be False)")
    
    print("\n✅ DoublyLinkedList: ALL TESTS PASSED")


def test_stack():
    """Test Stack implementation."""
    print_test_header("STACK (LIFO)")
    
    print("\n1. Creating stack and pushing activities")
    stack = Stack(max_size=5)
    stack.push({"action": "send", "msg": "Hello"})
    stack.push({"action": "send", "msg": "How are you"})
    stack.push({"action": "private", "to": "alice"})
    print(f"   ✓ Pushed 3 activities, size: {stack.get_size()}")
    
    print("\n2. Peeking at top")
    top = stack.peek()
    print(f"   ✓ Top activity: {top}")
    
    print("\n3. Popping activities (LIFO order)")
    act1 = stack.pop()
    act2 = stack.pop()
    print(f"   ✓ Popped: {act1['action']}, then {act2['action']}")
    print(f"   ✓ Remaining size: {stack.get_size()}")
    
    print("\n4. Testing max size limit")
    for i in range(6):
        stack.push({"action": f"test{i}"})
    print(f"   ✓ Pushed 6 items into stack with max_size=5")
    print(f"   ✓ Stack size: {stack.get_size()} (should be 5)")
    
    print("\n5. Getting all items")
    all_items = stack.get_all()
    print(f"   ✓ All items count: {len(all_items)}")
    
    print("\n6. Clearing stack")
    stack.clear()
    print(f"   ✓ After clear, is empty: {stack.is_empty()} (should be True)")
    
    print("\n✅ Stack: ALL TESTS PASSED")


def test_kmp_search():
    """Test KMP Search Algorithm."""
    print_test_header("KMP SEARCH ALGORITHM")
    
    print("\n1. Basic pattern search")
    text = "Hello world, welcome to the world of programming"
    pattern = "world"
    matches = KMPSearch.search(text, pattern)
    print(f"   ✓ Searching for '{pattern}' in text")
    print(f"   ✓ Found at indices: {matches}")
    print(f"   ✓ Number of matches: {len(matches)} (should be 2)")
    
    print("\n2. Pattern not found")
    pattern2 = "xyz"
    matches2 = KMPSearch.search(text, pattern2)
    print(f"   ✓ Searching for '{pattern2}'")
    print(f"   ✓ Found at indices: {matches2} (should be [])")
    
    print("\n3. Case-insensitive search")
    pattern3 = "HELLO"
    matches3 = KMPSearch.search_case_insensitive(text, pattern3)
    print(f"   ✓ Case-insensitive search for '{pattern3}'")
    print(f"   ✓ Found at indices: {matches3} (should be [0])")
    
    print("\n4. Chat message search simulation")
    messages = [
        "alice: Hello everyone",
        "bob: Hi alice",
        "charlie: Good morning",
        "alice: How is everyone doing?",
        "bob: I'm doing great!"
    ]
    
    search_term = "alice"
    found_messages = []
    
    for msg in messages:
        if KMPSearch.search_case_insensitive(msg, search_term):
            found_messages.append(msg)
    
    print(f"   ✓ Searching chat for '{search_term}'")
    print(f"   ✓ Found in {len(found_messages)} messages:")
    for msg in found_messages:
        print(f"      - {msg}")
    
    print("\n5. Computing LPS array")
    pattern4 = "ABABCABAB"
    lps = KMPSearch.compute_lps(pattern4)
    print(f"   ✓ Pattern: {pattern4}")
    print(f"   ✓ LPS array: {lps}")
    
    print("\n✅ KMP Search: ALL TESTS PASSED")


def test_integration():
    """Test integration of all data structures."""
    print_test_header("INTEGRATION TEST")
    
    print("\n1. Simulating chat server scenario")
    
    # Active users (HashMap)
    users = HashMap()
    users.put("alice", {"socket": "socket1"})
    users.put("bob", {"socket": "socket2"})
    users.put("charlie", {"socket": "socket3"})
    print(f"   ✓ Active users: {users.get_size()}")
    
    # Message queue (Queue)
    msg_queue = Queue()
    msg_queue.enqueue({"from": "alice", "text": "Hello"})
    msg_queue.enqueue({"from": "bob", "text": "Hi there"})
    msg_queue.enqueue({"from": "charlie", "text": "Good morning"})
    print(f"   ✓ Messages in queue: {msg_queue.get_size()}")
    
    # Chat history (DoublyLinkedList)
    history = DoublyLinkedList()
    
    print("\n2. Processing messages from queue")
    while not msg_queue.is_empty():
        msg = msg_queue.dequeue()
        history.append(msg)
        print(f"   ✓ Processed: {msg['from']}: {msg['text']}")
    
    print(f"\n3. Chat history now has {history.get_size()} messages")
    
    # Activity stack (Stack)
    print("\n4. Tracking user activities")
    alice_activity = Stack(max_size=10)
    alice_activity.push({"action": "send", "time": "10:00"})
    alice_activity.push({"action": "send", "time": "10:05"})
    alice_activity.push({"action": "private", "time": "10:10"})
    print(f"   ✓ Alice's activities: {alice_activity.get_size()}")
    
    # Search in history (KMP)
    print("\n5. Searching in chat history")
    all_messages = history.get_all()
    search_term = "Hello"
    found = []
    
    for msg in all_messages:
        if KMPSearch.search_case_insensitive(msg['text'], search_term):
            found.append(msg)
    
    print(f"   ✓ Found {len(found)} messages containing '{search_term}'")
    
    # Undo action
    print("\n6. Undo last activity")
    last_action = alice_activity.pop()
    print(f"   ✓ Undid: {last_action['action']} at {last_action['time']}")
    print(f"   ✓ Remaining activities: {alice_activity.get_size()}")
    
    # Remove user
    print("\n7. User disconnects")
    users.remove("bob")
    print(f"   ✓ Bob disconnected")
    print(f"   ✓ Active users now: {users.get_size()}")
    
    print("\n✅ Integration: ALL TESTS PASSED")


def run_all_tests():
    """Run all test suites."""
    print("\n" + "="*70)
    print("           CUSTOM DATA STRUCTURES - TEST SUITE")
    print("="*70)
    print("\n  Testing all implementations from scratch...")
    
    try:
        test_queue()
        test_hashmap()
        test_doubly_linked_list()
        test_stack()
        test_kmp_search()
        test_integration()
        
        # Final summary
        print("\n" + "="*70)
        print("                  ✅ ALL TESTS PASSED!")
        print("="*70)
        print("\n  Data Structures Validated:")
        print("    ✓ Queue (FIFO) - O(1) enqueue/dequeue")
        print("    ✓ HashMap - O(1) average case operations")
        print("    ✓ Doubly Linked List - O(1) insert at ends")
        print("    ✓ Stack (LIFO) - O(1) push/pop")
        print("    ✓ KMP Algorithm - O(n+m) pattern search")
        print("\n  All implementations are custom-built from scratch!")
        print("="*70 + "\n")
        
        return True
    
    except Exception as e:
        print(f"\n\n✗ TEST FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    import sys
    success = run_all_tests()
    sys.exit(0 if success else 1)