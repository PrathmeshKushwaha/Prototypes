"""
Custom Data Structures Implementation
Built from scratch without using Python's built-in collections
"""


# ==================== QUEUE (FIFO) ====================

class QueueNode:
    """Node for Queue linked list implementation."""
    
    def __init__(self, data):
        self.data = data
        self.next = None


class Queue:
    """
    FIFO Queue for real-time message handling.
    Implemented using linked list for O(1) enqueue and dequeue.
    """
    
    def __init__(self):
        """
        Initialize empty queue.
        Time Complexity: O(1)
        """
        self.front = None  # Pointer to front (dequeue from here)
        self.rear = None   # Pointer to rear (enqueue here)
        self.size = 0
    
    def enqueue(self, data):
        """
        Add element to the rear of queue.
        
        Args:
            data: Element to add
            
        Time Complexity: O(1)
        """
        new_node = QueueNode(data)
        
        if self.rear is None:
            # Empty queue
            self.front = self.rear = new_node
        else:
            # Add to rear
            self.rear.next = new_node
            self.rear = new_node
        
        self.size += 1
    
    def dequeue(self):
        """
        Remove and return element from front of queue.
        
        Returns:
            Element from front or None if empty
            
        Time Complexity: O(1)
        """
        if self.is_empty():
            return None
        
        data = self.front.data
        self.front = self.front.next
        
        if self.front is None:
            # Queue became empty
            self.rear = None
        
        self.size -= 1
        return data
    
    def peek(self):
        """
        View front element without removing.
        
        Time Complexity: O(1)
        """
        return self.front.data if self.front else None
    
    def is_empty(self):
        """
        Check if queue is empty.
        
        Time Complexity: O(1)
        """
        return self.front is None
    
    def get_size(self):
        """
        Get number of elements in queue.
        
        Time Complexity: O(1)
        """
        return self.size


# ==================== HASHMAP ====================

class HashMap:
    """
    HashMap for active user list using separate chaining.
    Custom implementation without using Python dict for storage.
    """
    
    def __init__(self, capacity=100):
        """
        Initialize HashMap.
        
        Args:
            capacity: Number of buckets
            
        Time Complexity: O(capacity)
        """
        self.capacity = capacity
        self.size = 0
        self.buckets = [[] for _ in range(capacity)]
    
    def _hash(self, key):
        """
        Hash function to compute bucket index.
        
        Args:
            key: Key to hash (string)
            
        Time Complexity: O(k) where k is key length
        """
        hash_val = 0
        for char in key:
            hash_val = (hash_val * 31 + ord(char)) % self.capacity
        return hash_val
    
    def put(self, key, value):
        """
        Insert or update key-value pair.
        
        Args:
            key: Key (username)
            value: Value (client handler)
            
        Time Complexity: O(1) average case, O(n) worst case
        """
        index = self._hash(key)
        bucket = self.buckets[index]
        
        # Check if key exists, update if found
        for i in range(len(bucket)):
            if bucket[i][0] == key:
                bucket[i] = (key, value)
                return
        
        # Key doesn't exist, add new entry
        bucket.append((key, value))
        self.size += 1
    
    def get(self, key):
        """
        Get value for key.
        
        Args:
            key: Key to lookup
            
        Returns:
            Value or None if not found
            
        Time Complexity: O(1) average case, O(n) worst case
        """
        index = self._hash(key)
        bucket = self.buckets[index]
        
        for k, v in bucket:
            if k == key:
                return v
        
        return None
    
    def remove(self, key):
        """
        Remove key-value pair.
        
        Args:
            key: Key to remove
            
        Returns:
            True if removed, False if not found
            
        Time Complexity: O(1) average case, O(n) worst case
        """
        index = self._hash(key)
        bucket = self.buckets[index]
        
        for i in range(len(bucket)):
            if bucket[i][0] == key:
                bucket.pop(i)
                self.size -= 1
                return True
        
        return False
    
    def contains(self, key):
        """
        Check if key exists.
        
        Time Complexity: O(1) average case
        """
        return self.get(key) is not None
    
    def keys(self):
        """
        Get all keys.
        
        Time Complexity: O(n)
        """
        all_keys = []
        for bucket in self.buckets:
            for k, v in bucket:
                all_keys.append(k)
        return all_keys
    
    def values(self):
        """
        Get all values.
        
        Time Complexity: O(n)
        """
        all_values = []
        for bucket in self.buckets:
            for k, v in bucket:
                all_values.append(v)
        return all_values
    
    def _hash(self, key):
        # Practical safety check: if key is None, use a default bucket
        if key is None:
            return 0
        
        hash_val = 0
        # Use str(key) so that if we pass an object by mistake, it doesn't crash
        for char in str(key):
            hash_val = (hash_val * 31 + ord(char)) % self.capacity
        return hash_val
    
    def get_size(self):
        """Get number of entries. Time Complexity: O(1)"""
        return self.size
    
    def is_empty(self):
        """Check if empty. Time Complexity: O(1)"""
        return self.size == 0


# ==================== DOUBLY LINKED LIST ====================

class DLLNode:
    """Node for Doubly Linked List."""
    
    def __init__(self, data):
        self.data = data
        self.prev = None
        self.next = None


class DoublyLinkedList:
    """
    Doubly Linked List for chat history.
    Allows bidirectional traversal and efficient insertion/deletion.
    """
    
    def __init__(self):
        """
        Initialize empty list.
        Time Complexity: O(1)
        """
        self.head = None
        self.tail = None
        self.size = 0
    
    def append(self, data):
        """
        Add element to end of list.
        
        Args:
            data: Element to add
            
        Time Complexity: O(1)
        """
        new_node = DLLNode(data)
        
        if self.head is None:
            # Empty list
            self.head = self.tail = new_node
        else:
            # Add to tail
            new_node.prev = self.tail
            self.tail.next = new_node
            self.tail = new_node
        
        self.size += 1
    
    def prepend(self, data):
        """
        Add element to beginning of list.
        
        Args:
            data: Element to add
            
        Time Complexity: O(1)
        """
        new_node = DLLNode(data)
        
        if self.head is None:
            # Empty list
            self.head = self.tail = new_node
        else:
            # Add to head
            new_node.next = self.head
            self.head.prev = new_node
            self.head = new_node
        
        self.size += 1
    
    def remove_by_value(self, value):
        """
        Removes a node containing the specified value.
        Time Complexity: O(n) to find, O(1) to re-link.
        """
        current = self.head
        while current:
            if current.data == value:
                if current.prev:
                    current.prev.next = current.next
                else:
                    self.head = current.next
                
                if current.next:
                    current.next.prev = current.prev
                else:
                    self.tail = current.prev
                
                self.size -= 1
                return True
            current = current.next
        return False

    def delete_last(self):
        """
        Delete last element.
        
        Returns:
            Deleted element or None if empty
            
        Time Complexity: O(1)
        """
        if self.tail is None:
            return None
        
        data = self.tail.data
        
        if self.head == self.tail:
            # Only one element
            self.head = self.tail = None
        else:
            self.tail = self.tail.prev
            self.tail.next = None
        
        self.size -= 1
        return data
    
    def get_all(self):
        """
        Get all elements in forward order.
        
        Returns:
            List of all elements
            
        Time Complexity: O(n)
        """
        result = []
        current = self.head
        
        while current:
            result.append(current.data)
            current = current.next
        
        return result
    
    def get_all_reverse(self):
        """
        Get all elements in reverse order.
        
        Returns:
            List of all elements in reverse
            
        Time Complexity: O(n)
        """
        result = []
        current = self.tail
        
        while current:
            result.append(current.data)
            current = current.prev
        
        return result
    
    def search(self, data):
        """
        Search for element.
        
        Args:
            data: Element to search
            
        Returns:
            True if found, False otherwise
            
        Time Complexity: O(n)
        """
        current = self.head
        
        while current:
            if current.data == data:
                return True
            current = current.next
        
        return False
    
    def get_size(self):
        """Get size. Time Complexity: O(1)"""
        return self.size
    
    def is_empty(self):
        """Check if empty. Time Complexity: O(1)"""
        return self.head is None


# ==================== STACK ====================

class Stack:
    """
    Stack for undo/redo functionality.
    LIFO (Last In First Out) structure.
    """
    
    def __init__(self, max_size=100):
        """
        Initialize empty stack.
        
        Args:
            max_size: Maximum capacity
            
        Time Complexity: O(1)
        """
        self.items = []
        self.max_size = max_size
    
    def push(self, item):
        """
        Push item onto stack.
        
        Args:
            item: Item to push
            
        Time Complexity: O(1) amortized
        """
        if len(self.items) >= self.max_size:
            # Remove oldest if at capacity
            self.items.pop(0)
        
        self.items.append(item)
    
    def pop(self):
        """
        Pop item from stack.
        
        Returns:
            Top item or None if empty
            
        Time Complexity: O(1)
        """
        if self.is_empty():
            return None
        return self.items.pop()
    
    def peek(self):
        """
        View top item without removing.
        
        Time Complexity: O(1)
        """
        if self.is_empty():
            return None
        return self.items[-1]
    
    def is_empty(self):
        """Check if empty. Time Complexity: O(1)"""
        return len(self.items) == 0
    
    def get_size(self):
        """Get size. Time Complexity: O(1)"""
        return len(self.items)
    
    def clear(self):
        """Clear stack. Time Complexity: O(1)"""
        self.items = []
    
    def get_all(self):
        """Get all items. Time Complexity: O(n)"""
        return self.items.copy()


# ==================== KMP SEARCH ALGORITHM ====================

class KMPSearch:
    """
    Knuth-Morris-Pratt string search algorithm.
    Efficient pattern matching in O(n + m) time.
    """
    
    @staticmethod
    def compute_lps(pattern):
        """
        Compute Longest Prefix Suffix (LPS) array.
        
        Args:
            pattern: Pattern string
            
        Returns:
            LPS array
            
        Time Complexity: O(m) where m is pattern length
        """
        m = len(pattern)
        lps = [0] * m
        length = 0  # Length of previous longest prefix suffix
        i = 1
        
        while i < m:
            if pattern[i] == pattern[length]:
                length += 1
                lps[i] = length
                i += 1
            else:
                if length != 0:
                    length = lps[length - 1]
                else:
                    lps[i] = 0
                    i += 1
        
        return lps
    
    @staticmethod
    def search(text, pattern):
        """
        Search for pattern in text using KMP algorithm.
        
        Args:
            text: Text to search in
            pattern: Pattern to find
            
        Returns:
            List of starting indices where pattern found
            
        Time Complexity: O(n + m) where n=text length, m=pattern length
        """
        if not pattern or not text:
            return []
        
        n = len(text)
        m = len(pattern)
        
        # Compute LPS array
        lps = KMPSearch.compute_lps(pattern)
        
        matches = []
        i = 0  # Index for text
        j = 0  # Index for pattern
        
        while i < n:
            if pattern[j] == text[i]:
                i += 1
                j += 1
            
            if j == m:
                # Pattern found at index i-j
                matches.append(i - j)
                j = lps[j - 1]
            elif i < n and pattern[j] != text[i]:
                if j != 0:
                    j = lps[j - 1]
                else:
                    i += 1
        
        return matches
    
    @staticmethod
    def search_case_insensitive(text, pattern):
        """
        Case-insensitive search.
        
        Time Complexity: O(n + m)
        """
        return KMPSearch.search(text.lower(), pattern.lower())